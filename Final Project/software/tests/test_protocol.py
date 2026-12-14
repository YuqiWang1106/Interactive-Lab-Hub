"""Check sender and receiver together with simulated outputs and socket."""

import contextlib
import importlib.util
import io
import runpy
import socket
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "receiver/led_receiver.py"
spec = importlib.util.spec_from_file_location("receiver_under_test", path)
receiver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receiver)
sender = runpy.run_path(str(ROOT / "sender/imu_sender.py"))


class Button:
    def __init__(self):
        self.on = False

    def begin(self):
        return True

    def LED_on(self, value):
        self.on = True

    def LED_off(self):
        self.on = False


class Motion:
    def __init__(self):
        self.count = 0

    def toggle(self):
        self.count += 1
        return True


class Audio:
    def __init__(self):
        self.playing = False

    def start(self):
        self.playing = True
        return True

    def stop(self):
        self.playing = False
        return True


class FakeSocket:
    def __init__(self, r):
        self.r = r
        self.packet = None

    def send(self, data):
        self.packet = data

    def settimeout(self, value):
        pass

    def recv(self, size):
        result = self.r.process(self.packet)
        if result is None:
            raise socket.timeout()
        return result


class Protocol(unittest.TestCase):
    def setUp(self):
        self.b = Button()
        self.m = Motion()
        self.a = Audio()
        self.r = receiver.Receiver(self.b, self.m, blink_interval=0.001, audio=self.a)
        self.addCleanup(self.r.close)
        self.session = "a" * 32

    def send(self, n, action):
        return sender["send_state"](
            FakeSocket(self.r), self.session, n, action, attempts=1
        )

    def test_sender_servo_retries_and_distinct_events(self):
        self.assertTrue(self.send(1, "SERVO"))
        self.assertTrue(self.send(1, "SERVO"))
        self.assertTrue(self.send(1, "SERVO"))
        self.assertEqual(self.m.count, 1)
        self.assertTrue(self.send(2, "SERVO"))
        self.assertEqual(self.m.count, 2)

    def test_original_protocol_kept(self):
        self.assertTrue(self.send(1, "UP"))
        self.assertTrue(self.b.on)
        self.assertTrue(self.send(2, "DOWN"))
        self.assertFalse(self.b.on)
        self.assertTrue(self.send(3, "RIGHT"))
        self.assertTrue(self.a.playing)
        self.assertTrue(self.send(4, "LEFT"))
        self.assertFalse(self.a.playing)
        msg = b"WAND2 " + receiver.PAIR + b" " + self.session.encode() + b" 5 CIRCLE"
        self.assertEqual(
            self.r.process(msg),
            b"ACK2 " + receiver.PAIR + b" " + self.session.encode() + b" 5 TOGGLED",
        )
        self.assertEqual(self.m.count, 1)

    def test_real_state_publisher_repeated_heartbeats(self):
        publisher = sender["StatePublisher"](FakeSocket(self.r))
        with (
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            publisher.start()
            try:
                publisher.publish("SERVO")
                time.sleep(2.3)
                self.assertEqual(self.m.count, 1)
                publisher.publish("SERVO")
                time.sleep(0.15)
                self.assertEqual(self.m.count, 2)
            finally:
                publisher.close()


if __name__ == "__main__":
    unittest.main()
