#!/usr/bin/env python3
"""Exercise ServoMotion with fake hardware; no GPIO, I2C or servo is used.

Run from software/ with python3 -m unittest discover -s tests.
"""

import runpy
from pathlib import Path
import threading
import time
import unittest

root = Path(__file__).resolve().parents[1]
servo_class = runpy.run_path(str(root / "receiver/led_receiver.py"))["ServoMotion"]


class FakeBus:
    def isDeviceConnected(self, address):
        return address == 0x40

    def writeByte(self, address, register, value):
        pass


class FakePCA:
    def set_invrt_bit(self, value):
        pass

    def set_outdrv_bit(self, value):
        pass

    def set_och_bit(self, value):
        pass


class FakeHat:
    def __init__(self):
        self.PCA9685 = FakePCA()
        self.cv = threading.Condition()
        self.writes = []

    def wake(self):
        pass

    def move_servo_position(self, channel, position, swing):
        with self.cv:
            self.writes.append((channel, position, swing, time.monotonic()))
            self.cv.notify_all()

    def snapshot(self):
        with self.cv:
            return list(self.writes)

    def wait_count(self, count, timeout=4):
        with self.cv:
            if not self.cv.wait_for(lambda: len(self.writes) >= count, timeout):
                raise AssertionError(
                    f"Expected at least {count} writes, got {self.writes!r}"
                )
            return list(self.writes)


class ServoCenterTest(unittest.TestCase):
    def setUp(self):
        self.hat = FakeHat()
        self.motion = servo_class(
            channel=0,
            low=10,
            high=80,
            interval=0.04,
            bus_factory=FakeBus,
            hat_factory=lambda: self.hat,
        )

    def tearDown(self):
        self.motion.close()

    def toggle_with_index(self):
        # Servo writes and toggle use the same motion lock, so this snapshot is
        # a deterministic boundary even with the worker thread running.
        with self.motion.cv:
            index = len(self.hat.snapshot())
            self.assertTrue(self.motion.toggle())
            return index

    def test_start_stop_and_restart_center(self):
        first = self.toggle_with_index()
        writes = self.hat.wait_count(first + 1)
        self.assertEqual(writes[first][1], 45, "Starting must command midpoint first")
        time.sleep(0.7)
        self.assertEqual(
            len(self.hat.snapshot()),
            first + 1,
            "Allow time for the physical servo to reach center before sweeping",
        )
        writes = self.hat.wait_count(first + 7)
        self.assertNotEqual(writes[-1][1], 45, "Test needs to stop away from midpoint")

        stop = self.toggle_with_index()
        writes = self.hat.wait_count(stop + 1)
        self.assertEqual(writes[stop][1], 45, "Stopping must command midpoint")
        time.sleep(1.1)
        self.assertEqual(
            len(self.hat.snapshot()), stop + 1, "Servo must remain still after stop"
        )

        restart = self.toggle_with_index()
        writes = self.hat.wait_count(restart + 1)
        self.assertEqual(
            writes[restart][1], 45, "Every restart must command midpoint first"
        )
        time.sleep(0.7)
        self.assertEqual(
            len(self.hat.snapshot()), restart + 1, "Restart must allow time to center"
        )
        self.hat.wait_count(restart + 4)
        writes = self.hat.snapshot()
        self.assertTrue(
            all(c == 0 and 10 <= p <= 80 and s == 90 for c, p, s, _ in writes)
        )

    def test_rapid_stop_then_start_still_centers(self):
        self.toggle_with_index()
        self.hat.wait_count(5)
        with self.motion.cv:
            boundary = len(self.hat.snapshot())
            self.assertTrue(self.motion.toggle())  # stop
            self.assertTrue(self.motion.toggle())  # start before worker can react
        writes = self.hat.wait_count(boundary + 1)
        self.assertEqual(
            writes[boundary][1], 45, "Rapid stop/start must return to midpoint"
        )
        time.sleep(0.7)
        writes = self.hat.snapshot()
        self.assertTrue(
            all(p == 45 for _, p, _, _ in writes[boundary:]),
            "Only center commands may occur before sweeping resumes",
        )
        first_sweep = len(writes)
        writes = self.hat.wait_count(first_sweep + 1)
        self.assertNotEqual(
            writes[first_sweep][1], 45, "Sweeping must eventually resume"
        )
        last_center_at = max(
            t for _, p, _, t in writes[boundary:first_sweep] if p == 45
        )
        self.assertGreaterEqual(
            writes[first_sweep][3] - last_center_at,
            0.75,
            "Allow time for the last center command before sweeping",
        )
        self.assertTrue(all(10 <= p <= 80 for _, p, _, _ in writes))

    def test_stop_during_start_centering_stays_centered(self):
        first = self.toggle_with_index()
        self.hat.wait_count(first + 1)
        stop = self.toggle_with_index()
        time.sleep(1.4)
        writes = self.hat.snapshot()
        self.assertTrue(
            all(p == 45 for _, p, _, _ in writes[stop:]),
            "Stop during centering must not begin a sweep",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
