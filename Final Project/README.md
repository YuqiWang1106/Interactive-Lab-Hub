# Spellcaster: The Cursed Grimoire

**Yuqi Wang and Jerry Lee** · Interactive Device Design · Fall 2026

When the screen says *Lumos*, you have ten seconds to make the treasure chest light up. Pick up the wand, swing it up once and wait for the green light. The tricky part is what you do with your hand next.

[**Download the full playtest video** (2:15, MP4, 30 MB)](https://raw.githubusercontent.com/YuqiWang1106/Interactive-Lab-Hub/Fall2026/Final%20Project/media/testing/playtest.mp4) · [Build the props](design/README.md) · [Wire and run both Pis](software/README.md) · [See the build photos](media/README.md)

![Our finished blue chest with the green light on, the yellow wand and the Pi that runs the game](media/photos/spellcaster.jpg)

## What we wanted to make

We wanted to make a game that someone could walk up to and try in a few minutes. I liked the idea that the person next to you could tell if a spell worked just by looking at the chest. That gave us a reason to put a real light, a moving pointer and a speaker across the table from the player.

Our [first proposal](media/process/original-proposal.png) included voice commands to create spells and MQTT to control several devices. Once we tried the wand, we spent most of our time figuring out when one gesture ended and the next one started. We dropped voice input, put the effects in one chest and sent commands directly between two Raspberry Pis over Wi-Fi using UDP.

| Early wand sketch | Original communication plan | Chest and its effects |
| --- | --- | --- |
| ![Hand holding the wired wand](media/process/sketch-1.png) | ![Early plan with MQTT between the two Pis](media/process/sketch-2.png) | ![Sketch of the chest, light, pointer and sound](media/process/sketch-3.png) |

### How the plan changed

| When | What we worked on |
| --- | --- |
| Nov 9–15 | Sketched the idea, picked the gestures and decided what each Pi would do. |
| Nov 16–22 | Read the motion sensor, recorded examples and trained the first gesture model. |
| Nov 23–30 | Got the light working across two Pis, then added the servo and music. Tested each output separately. |
| Dec 1–6 | Printed and assembled the wand and chest. Adjusted the pointer travel and tried timed rounds on the small display. |
| Dec 7–13 | Let other people play, collected more examples with the printed wand, refined the game timing and added combos and curses. Recorded a playtest and organized the build files. |
| Dec 14 | Documentation due. |

### Parts we used

| Where | Parts for one set |
| --- | --- |
| Player's side | One Raspberry Pi 5, Adafruit 1.14-inch Mini PiTFT, LSM6DS3TR-C accelerometer and gyroscope (IMU), four-wire STEMMA QT cable and printed wand |
| Inside the chest | One Raspberry Pi 5, SparkFun Pi Servo pHAT, SG90 micro servo with horn, SparkFun Qwiic Button with a green LED, Qwiic cable, USB speaker and printed chest with a star pointer |
| Shared setup | Two microSD cards, two USB-C power supplies, Wi-Fi, a laptop for the terminals, clear tape and small cable ties. We printed the parts on a Bambu Lab X1 Carbon. |

**Backup plan.** If the chest Pi is offline, we can still play with the real wand using `--mode game --no-receiver`. If the display is busy, `--no-display` keeps the prompts in the terminal. We also kept a [keyboard demo](software/README.md#test-one-part-at-a-time) to check the game rules without either Pi.

## Playing a round

Rest the wand during **GET READY**. The game hides the next spell until **CAST NOW**. Make one short movement, then pause. In a regular round, a correct first try earns one point. Each miss takes a quarter point off what you can still earn that round. The game gives you a moment to reset before you try again.

<img src="media/photos/display.jpg" width="205" alt="Sonorus and the swing right instruction on the Mini PiTFT">
<img src="media/photos/terminal.jpg" width="205" alt="All six moves, current target and score on the terminal">

| Spell | What you do | What happens on a correct cast |
| --- | --- | --- |
| Lumos | Swing up | The front light turns on. |
| Nox | Swing down | The light turns off. |
| Alohomora | Draw a small circle | The star starts sweeping. A second successful circle stops it at the center. The light flashes twice each time. |
| Sonorus | Swing right | Music starts looping inside the chest. |
| Silencio | Swing left | The music stops. |
| Immobulus | Hold still for 2.5 seconds | You score without changing anything on the chest. |

Later rounds can ask for a sequence of two to six spells. A perfect combo earns five points. There are also five special rounds called curses, worth three points each. In *Siren's Curse* you start the music, freeze and then stop it. In *Mirror Hex* you have to do the opposite of the direction shown.

## From the first prototype to the final build

### Keeping the sensor still inside a moving wand

My first clips were hard to press over the sensor. I didn't want to push on the components every time I opened the handle. I changed the grip to two round halves with a shallow pocket and rails for a sliding cover. For the wand we played with, I used clear tape to hold the board flat. I could open it again and check the plug without forcing anything.

| First clip design | Revised pocket and sliding cover | How we secured the sensor |
| --- | --- | --- |
| ![Two narrow clips over the IMU](media/process/grip-clips.png) | ![Sliding frame over the board edges](design/wand/imu-seated.png) | <img src="media/photos/sensor-tape.jpg" width="180" alt="Tape holding the live IMU inside the open black grip"> |

### Making the chest readable from across the table

The first chest was a plain rounded box. I added raised bands, grooves and the same small star as the one on the grip. The yellow pointer stands out against the blue lid. The servo turns only the pointer, so we can still open the lid by hand to reach the wiring.

| First model | Revised model | Printed lid |
| --- | --- | --- |
| ![Early plain lid](media/process/first-chest.png) | ![Ribbed lid, star details and front light](design/chest/overview.png) | <img src="media/photos/light.jpg" width="180" alt="Yellow pointer above the green light on the finished chest"> |

During testing, I could hear the servo but could barely see the pointer move. Its range was set to 40–50 in the servo library. I widened it to 10–80. It also used to stop wherever it happened to be. Now it goes to 45, waits 0.8 seconds and starts sweeping. When it stops, it returns to 45. That gives the player a clear resting position.

### Giving the player time to reset

An early problem was that bringing the wand back down after an upward swing could look like a second spell. We added a preparation period and a short pause after a miss. During combos the game waits briefly for the wand to settle before starting the clock for the next move.

Putting the sensor inside the printed handle also changed how we held it. Circles and left swings became less consistent, so we recorded more examples with the assembled wand. For a moving spell, the wand Pi now takes about two seconds of motion data, calculates 80 features and runs a random forest classifier. For the stillness challenge, the game times how long the wand stays steady.

**We checked the archived data separately.** The [training script](software/sender/train_gestures.py) classified 648 of 653 recorded trials correctly in five-fold cross-validation ([99.2%, full results](software/sender/evaluation.txt)). We kept each recording together when splitting the data. The same person could appear in several folds, so this number doesn't tell us how often a new player will succeed.

## Testing with people

We wanted to know whether someone could follow the prompts, move comfortably with the cable attached and tell when a spell worked. About 10–15 people tried the game across our informal sessions. We played a round first to show them the timing, pointed out the short cable and handed over the wand. The [full recording](media/testing/playtest.mp4) follows one player using the final build.

[![Playtest excerpt showing the player's upward swing and the green light coming on](media/testing/lumos.gif)](https://raw.githubusercontent.com/YuqiWang1106/Interactive-Lab-Hub/Fall2026/Final%20Project/media/testing/playtest.mp4)

*At 1:06 the light is off. The player raises the wand around 1:07, and by 1:09 the front of the chest is green. The first 12 seconds of the video also show the pointer changing direction.*

Holding still and swinging up were the easiest moves. People had more trouble with the circle and the downward swing. One possibility is that part of a wide circle looks like a sideways swing to the sensor. We would need labeled attempts from more players to check that.

The player in the video started with large movements and shortened them as they got used to the cable. People also needed time to read the countdown and score on the small screen. The most useful suggestions were a longer cable, a larger display and a practice round. We made no further changes after filming.

## Rebuilding Spellcaster

Start with the [printing and assembly guide](design/README.md), then follow the [wiring, installation and launch instructions](software/README.md). Start the receiver first. Test the light with `--test up` and `--test down` before trying the game. That way, if the light stays off, you can check the network and wiring before spending time on your swing.

| What you need | Files |
| --- | --- |
| Wand sensing and game | [Sender](software/sender/imu_sender.py) · [Game and display](software/sender/spellcaster_game.py) · [All sender files](software/sender/) |
| Gesture model | [Recording script](software/sender/record_gestures.py) · [Training data](software/sender/gesture_data.csv) · [Saved model](software/sender/spellcaster_model.joblib) · [Prediction test](software/sender/predict_live.py) |
| Chest outputs | [Receiver](software/receiver/led_receiver.py) · [Music](software/receiver/music.wav) · [Dependencies](software/receiver/requirements-receiver.txt) |
| Wand design | [Blender model](design/wand/wand_slide_assembly.blend) · [Source](design/wand/source/) · [STLs](design/wand/print/) |
| Chest design | [Blender model](design/chest/model.blend) · [Source](design/chest/source/) · [STLs](design/chest/print/) · [3MF plates](design/chest/plates/) · [Fit tests](design/chest/optional_fit/) |

## What I would do differently

I spent a lot of time getting the IMU to fit inside the grip. I wish I had handed someone the wand with the cable attached much earlier. I knew how far I could move my hand because I had been testing it for days. A new player had no reason to know that. Next time I would start with a rough handle, the actual cable and a practice spell, then watch how far people naturally reach before deciding where to put the Pi.

**Team.** I designed and printed the wand and chest, wired the receiver and worked on the light, servo and audio code. Jerry Lee built the sensing and training pipeline, game logic and display. We connected the two Pis and tested the game together. The shared [project repository](https://github.com/JJL4/Interactive-Lab-Hub/tree/Fall2026/Spellcaster) includes our early sketches and Jerry's account of the project.

**Tools.** I used ChatGPT and Codex to help debug the code, script the Blender models, organize the files and draft and edit this write-up.
