# Running Spellcaster

The wand Pi runs the game and decides whether a cast counts. The chest Pi only needs the receiver and its music file. Open a terminal on each Pi, either directly or over SSH. Start the chest first so you can test one light command before playing.

```text
Wand IMU ── I²C ── Wand Pi ── SPI ── Mini PiTFT
                     │   ▲
          WAND2 cast │   │ ACK2 reply   (UDP 47635)
                     ▼   │
                   Chest Pi ── USB ── Speaker
                     ├── I²C ── Qwiic Button LED
                     └── I²C ── Servo pHAT ── Channel 0 ── Star pointer
```

A correct moving spell sends a command. For example, a circle sends `SERVO` and the chest replies `ACTIVATE`. The sender can retry a packet if it misses a reply. The chest checks the session and sequence number so a repeated packet won't toggle the pointer again. A second intentional circle gets a new number.

## Connect the hardware

Power off both Pis while connecting the boards. Use separate USB-C power supplies and connect the Pis to a network where they can reach each other.

| Pi | Part | Connection |
| --- | --- | --- |
| Wand | Adafruit Mini PiTFT, 1.14-inch ST7789 | Mount on the GPIO header. The display uses SPI, with BCM GPIO 5 for CS, 25 for DC and 22 for the backlight. The default layout is 240 × 135. |
| Wand | LSM6DS3TR-C IMU | Run the four-wire I²C cable from the handle to the Mini PiTFT’s STEMMA QT port. We used address `0x6A`. |
| Chest | SparkFun Pi Servo pHAT | Mount on the GPIO header. Look for I²C address `0x40`. Plug the pointer servo into channel 0, following the signal, power and ground markings. |
| Chest | SparkFun Qwiic Button | Connect via Qwiic to the I²C bus at `0x6F`. We use its green LED as the light. |
| Chest | Speaker | Connect to USB. The receiver plays [music.wav](receiver/music.wav) with `aplay`. |

## Set up both Pis

These commands assume a new checkout in your home directory on Raspberry Pi OS. Check that the wand Pi has Python 3.11 or newer for [scikit-learn 1.9.1](https://pypi.org/project/scikit-learn/1.9.1/), the version recorded in our saved model.

```bash
sudo apt update
sudo apt install -y git python3-venv python3-pip i2c-tools
python3 --version
cd ~
git clone --branch Fall2026 --single-branch --depth 1 --filter=blob:none --sparse https://github.com/YuqiWang1106/Interactive-Lab-Hub.git
git -C Interactive-Lab-Hub sparse-checkout set "Final Project/software"
sudo raspi-config
```

Under **Interface Options**, enable I²C on both Pis and SPI on the wand Pi. Reboot if prompted. Run `sudo i2cdetect -y 1` on each Pi and compare the addresses with the table above.

## 1. Start the chest

Run this on the receiver Pi. Note the wireless IPv4 address printed by `hostname -I`. You will need it on the wand Pi.

```bash
cd "$HOME/Interactive-Lab-Hub/Final Project/software/receiver"
sudo apt install -y alsa-utils
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install -r requirements-receiver.txt
hostname -I
aplay -L
python led_receiver.py --servo-channel 0
```

Leave this terminal open when it shows `Listening on 0.0.0.0:47635`. Our speaker was listed as `plughw:CARD=UACDemoV10,DEV=0`. If yours is different, stop the receiver with Ctrl+C and run `python led_receiver.py --audio-device 'DEVICE_NAME'` with the name from `aplay -L`.

## 2. Start the wand

On the wand Pi, install the [sender dependencies](sender/requirements.txt) and check the sensor.

```bash
cd "$HOME/Interactive-Lab-Hub/Final Project/software/sender"
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python test.py
```

Move the wand. The acceleration and rotation readings should change. Press Ctrl+C to finish the check. In the same terminal, enter the chest’s IP when prompted.

```bash
read -rp "Chest IP address: " CHEST_IP
python imu_sender.py --receiver "$CHEST_IP" --test up
python imu_sender.py --receiver "$CHEST_IP" --test down
python imu_sender.py --receiver "$CHEST_IP" --mode game
```

The green light should turn on and off before the game starts. Rest the wand during **GET READY**. When **CAST NOW** appears, make one short movement, then hold the wand still again. If the target is Immobulus, stay still for 2.5 seconds. Press Ctrl+C to quit.

For the next session, open each Pi’s folder again, run `source .venv/bin/activate`, and repeat the launch commands. Check the IP again after reconnecting to Wi-Fi.

## Test one part at a time

Run these from [sender](sender/) with the game stopped.

| What to try | Command or check |
| --- | --- |
| Play with a keyboard on macOS or Linux | `python3 spellcaster_game.py --demo --no-display`. Space skips the introduction, 1–6 select the spells in the displayed order, and Q (lowercase `q`) quits. |
| Use the real wand without the chest | `python imu_sender.py --mode game --no-receiver` |
| Test a cast without sending anything | `python predict_live.py`. Press Enter and move once during the two-second recording. |
| Test a chest output without the IMU | Use `--test right` for music, `--test left` for silence or `--test servo` for the pointer in place of `--test up` above. Run the servo command twice, a few seconds apart, to start and stop. |
| Play without the TFT | Add `--no-display` to the game command. [The screen helper](sender/piscreen_handoff.py) normally pauses an active `piscreen.service` and restores it when you exit. If it cannot stop the service, terminal mode skips that step. |

If you see `Address already in use`, check `ss -lunp 'sport = :47635'` on the chest. Run only one receiver. If the sender reports no ACK, check the receiver IP and UDP port 47635. Leave `SPELLCASTER_PAIR` unset for the included pair of programs. An ACK means the receiver accepted the command. Check the light, sound and pointer separately.

### Automated checks without hardware

From the `software` folder, run `python3 -m unittest discover -s tests -v`. The [protocol tests](tests/test_protocol.py) use a simulated socket, button, speaker and servo to check acknowledgments and duplicate commands. The [motion tests](tests/test_servo_center.py) check centering at start, stop and rapid restart with a simulated servo board. These tests cannot check the physical mounting or Wi-Fi.

## Rebuild the gesture model

The game comes with a [trained model](sender/spellcaster_model.joblib). To make a new one, run the following in `sender/`. Recording appends trials to the [CSV](sender/gesture_data.csv). Skip the first command to train only on the archived data. Keep copies of the model and CSV before experimenting.

```bash
python record_gestures.py
python train_gestures.py
python predict_live.py
```

Each trial records about two seconds of acceleration and rotation along three axes. [The training script](sender/train_gestures.py) calculates 80 features per trial, evaluates a 350-tree random forest in five folds, then fits all the trials and saves a new model. We kept all readings from a single gesture together during evaluation. This measures accuracy on recorded gestures. A new player may hold the wand differently. See the [evaluation from this CSV](sender/evaluation.txt) for per-class counts and the confusion matrix.

## Code and version notes

The [sender](sender/imu_sender.py), [game](sender/spellcaster_game.py), training files and music come from [Jerry Lee’s project snapshot](https://github.com/JJL4/Interactive-Lab-Hub/tree/7ffbd41d15b8a443c30fbc0e021b02c094b17a40/Spellcaster). We grouped the files by Pi and pinned the sender’s scikit-learn version to match the model. The [receiver](receiver/led_receiver.py) here is the version we used on Yuqi’s Pi. It widens the pointer’s sweep from 40–50 to 10–80 in the servo library’s units. Each start sends the pointer to 45 and waits 0.8 seconds before sweeping. The next circle returns it to 45 and stops. The button LED flashes twice on either command.
