# Building the wand and treasure chest

The wand and chest share a small four-point star and a pair of grooves. The yellow parts make the motion easy to see. We put the sensor in the grip so we could keep the tip light. On the chest, the servo turns the pointer. You open the lid by hand.

| [Wand model](wand/wand_slide_assembly.blend) | [Chest model](chest/model.blend) |
| --- | --- |
| ![Wand with a tapered yellow shaft and a round grip](wand/overview.png) | ![Closed chest with a star pointer on the curved lid](chest/overview.png) |

These are CAD views. The colors help identify parts. We used a dark grip on the finished wand.

## What to print

For one set, print one of each part. You can skip the sliding cover if you use tape alone. Use millimeters and 100% scale. In Bambu Studio, select the X1 Carbon and your actual filament. Keep the supplied part orientations and check the layer preview for support inside the slots, under the arch and around the hinge. Remove any support from the rails before sliding the pieces together.

| Wand part | Purpose | Placement on the bed |
| --- | --- | --- |
| [Lower grip](wand/print/grip_bottom.stl) | Supports the sensor board and guides its cover | Stand on the semicircular end |
| [Upper grip](wand/print/grip_top.stl) | Closes the handle with four internal tabs | Stand on the semicircular end |
| [Sliding cover](wand/print/imu_slide_cover.stl) | Optional retainer for the IMU board | Broad flat face down, feet up |
| [Yellow shaft](wand/print/wand_shaft.stl) | Tapered wand tip with a collar inside the grip | Long flat face down |

The grip is 120 mm long and 36 mm across. The shaft is 238 mm long, of which 18 mm fits inside the grip. The assembled wand is about 340 mm long. A brim of about 8 mm helps the tall grip halves stay on the bed. Try the lower grip and cover first if you are using a different sensor board.

For the chest, open each of the three **3MF plates** once, or use the individual **STL files** in the same row. Both choices give you the same five parts. The plates contain geometry and color assignments. Choose your own printer and slicing settings before printing.

| Plate | Individual parts | Print orientation |
| --- | --- | --- |
| [01 · Blue](chest/plates/01-blue-base-and-parts.3mf) | [Base](chest/print/Base_Box.stl), [servo tray](chest/print/Lid_ServoTray.stl), [hinge pin](chest/print/Pin_Axle.stl) | Base open side up, tray and pin flat |
| [02 · Blue](chest/plates/02-blue-lid.3mf) | [One-piece lid](chest/print/Lid_Canopy.stl) | Flat strip at the top of the arch against the bed, inside facing up |
| [03 · Yellow](chest/plates/03-yellow-pointer.3mf) | [Star pointer](chest/print/Lid_Pointer.stl) | Flat on the bed |

The body is 200 × 140 mm before the raised details and the hinge. Allow about 151 mm of total depth. If you want to check the fit first, the [Pi dock](chest/optional_fit/Test_Pi_Dock.stl), [LED opening](chest/optional_fit/Test_LED.stl) and [servo mount](chest/optional_fit/Test_Servo.stl) are small sections of the actual case. They are separate test prints.

## Assembling the wand

We used tape to hold the IMU in the prototype. The lower shell also has rails for a removable cover. The model assumes a 25 × 18 mm board about 1.6 mm thick. The green block in these views shows the board outline only. Check the connector and solder joints on your board before closing the grip.

| Start at the cable end | Slide the frame over the board |
| --- | --- |
| ![A small windowed frame at the entrance of the guide rails](wand/imu-open.png) | ![Frame centered over the board with the middle exposed](wand/imu-seated.png) |

1. With power disconnected, plug the four-wire cable into the IMU. Lay the board flat between the end stops. Keep its orientation consistent with how you recorded the gestures. Route the wire through the rear opening and leave a small bend near the plug.
2. Hold the board in place with tape across clear edges. If using the cover, point its feet toward the board and slide it from the cable end toward the shaft. Check that the feet touch only the bare edges. Tape the frame to the plastic rail so it cannot slide back. If the plug or components get in the way, use tape alone.
3. Seat the raised collar on the shaft in the matching recess at the front of the grip. Check that the cable is inside its channel, line up the four tabs and press the halves together. Try a gentle swing. If the sensor rattles, secure it before collecting more data.

## Assembling the chest

<img src="chest/interior.png" width="560" alt="Open chest with the Pi on the left, an upright speaker on the right and the servo cradle under the lid">

The green and gray blocks show how much space we reserved for the Pi and speaker. For assembly, keep the power disconnected and the front light facing you.

1. **Pi and light.** Place the Pi on the left, with its USB-C port facing the side opening. The four 2.3 mm locating pins are spaced 49 × 58 mm apart. Check that the mounting holes are free, especially if the HAT has standoffs. Use short strips of tape from clear board edges to the plastic pads. Plug the Qwiic cable into the 25 × 25 mm light board, sit it on the two front ledges and center the 8 mm green cap in the 10.4 mm opening. Tape the edges to the supports.
2. **Speaker.** Stand the 84 × 43 × 32 mm speaker between the stops on the right. Its long edge runs front to back, with the grille facing the slots. The two pairs of openings in the floor take cable ties if needed. Keep the USB cable clear of the lid.
3. **Hinge and servo.** Line up the four hinge sections, slide the pin through and secure its slotted end with a small tie. Fit the servo from inside the lid with the shaft pointing through the opening. Slide the tray under the motor, then tape its exposed tab to the rail. We also used tape to steady the servo housing. Leave a loop of wire by the hinge and connect the servo to channel 0 on the Pi Servo HAT.
4. **Pointer.** The 94.5 mm printed pointer has a hole for access to the center screw. Use the horn supplied with the servo to engage the shaft teeth. One way to attach the pointer is to place the horn underneath it and secure the two pieces through the paired slots with two narrow ties. Center the servo, disconnect power, align the pointer and secure the horn with its original screw. Check clearance with a short sweep before increasing the range.

Our servo body measured about 20 × 12 mm, with 32 mm across the mounting tabs. The shaft top was about 39 mm above the bottom of the motor and 11 mm above the tabs. If the tray presses on the wire or the tabs cannot sit flat, check those dimensions against the servo test print.

See the [build photos](../media/README.md) for the actual grip, wiring and servo position.

## Editing or rebuilding the models

Open the two Blender files linked above to edit the individual meshes, or change the dimensions in the [wand script](wand/source/build.py) and the chest [base](chest/source/base.py) and [lid](chest/source/lid.py) scripts. The [assembly script](chest/source/assemble.py) combines the chest parts and makes the hinge pin and three fit tests.

We checked the following commands with Blender 5.3. Run them from this `design` folder with Blender on your path. The last command uses regular Python with NumPy installed.

```bash
blender --background --factory-startup --python-exit-code 1 --python wand/source/build.py
blender --background --factory-startup --python-exit-code 1 --python chest/source/assemble.py
python3 chest/source/plates.py
```

The scripts write to `wand/generated/` and `chest/generated/`. The [plate script](chest/source/plates.py) checks the five chest meshes and their positions on the bed. It uses the rebuilt STLs when present and otherwise reads the included ones. If you edit a mesh directly in Blender, export your edited mesh separately. Running the scripts rebuilds the original scripted geometry.
