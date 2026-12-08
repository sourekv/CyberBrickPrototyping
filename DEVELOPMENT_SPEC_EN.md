# Specification: project development and a sound module test platform

[Česky](DEVELOPMENT_SPEC_CS.md) | English

State of 2026-11-30. Specification for the next work: renaming the project, shared code for several products, development of the remote control, and a new product: a platform for testing the sound module of the `CyberBrickSound` project.

## Goal

1. "CyberBrick Prototyping Remote Control" becomes a shared project for printed CyberBrick parts with several products. The first two: the **remote control** (finished, verified by printing) and the **sound module test platform** (new).
2. The products share code, module data and check scripts in `fusion/common` and `scripts/`. Each product has its own Fusion script, settings window and version.
3. The move does not change the remote: the board and the test pieces come out the same as in version z6.

## Starting point

**Remote control** (`fusion/CyberBrickRemote`, version z6):

- The full default board has been printed and fitted. The modules, the switch and the 14500 battery with its strap fit, and the Manufacturing defaults hold.
- The Box AAA test piece and the Pozice (slot) test piece with raised blocks (CableGap 4.5 mm) are verified as well.
- Module data: `modules/modules.json`, `modules/slot.json` and the simplified meshes `modules/*.stl`. `scripts/prepare_modules.py` and `scripts/prepare_slot.py` make them from Bambu's official CAD (`scripts/download_cad.ps1`).

**Sound module** (project `CyberBrickSound` in the sibling folder `..\CyberBrickSound`, its own git, hardware licence CERN-OHL-S-2.0):

- Shield rev A: board 29 x 30 mm, four 2.7 mm holes 23.0 x 24.0 mm apart, 3 mm from the edges. This is **the same outline and the same holes as the XA004 receiver shield**.
- An ESP32-S3-Zero (18 x 23.5 mm) sits on the shield in a socket; the whole stack is about 14 mm tall.
- J1 is a right-angle S, V, G header at the USB end. Its cable goes to the receiver's S4 header and carries both data and power.
- J2 is a JST SH 1.0 mm speaker connector at the opposite end. The IC007 cable is 20 cm long.
- The Zero's USB-C and Boot/Reset buttons must stay reachable. The status RGB LED and the red power LED should be visible.
- Speaker box for the 40 mm speaker (`hardware/speaker_box/`): a cylinder with a screw cap, diameter 46.7 mm, height 53.8 mm (30 ml) or 39.2 mm (15 ml), cap 51.5 x 10 mm. The cable leaves through the side.
- The module draws about 57 mA idle and 105 mA at full throttle, powered from the receiver's S4 header (4.94 V).

**Receiver XA003 + XA004**: `scripts/download_cad.ps1` fetches its CAD model (commit 705906b). Outline 29 x 30 mm, stack height 21.5 mm.

## Stage 1: renaming the project

New name: **`CyberBrickPrototyping`**, folder `CyberBrickPrototyping` next to the other projects (`..\CyberBrickPrototyping`).

1. Rename the folder while no Claude conversation and no Fusion runs in it. The git history stays, because the whole folder is renamed including `.git`.
2. In Fusion, unlink `fusion/CyberBrick_Remote` and `fusion/CyberBrick_StepExport` from the old path and link them again from the new one (Scripts and Add-Ins > + icon).
3. Claude's project memory is stored by folder path. Copy the files from `%USERPROFILE%\.claude\projects\<old path>\memory\` (the folder path with every character except letters and digits replaced by a dash) into the folder of the new path and continue the conversation opened in the new folder.
4. Split the documentation:
   - `README.md` (bilingual since 2026-12-06; formerly `README_CS.md` and `README_EN.md`): project overview, list of products, shared parts and links;
   - `MANUAL_CS.md` / `MANUAL_EN.md` stays the remote control manual, titled "Remote control";
   - a new manual `RECEIVER_CS.md` / `RECEIVER_EN.md` for the receiver board;
   - `CHANGE_REQUESTS` and `LAYOUT_EDITING` apply to both products; add the new terms to the glossary.
5. Replace absolute paths in scripts and documents with relative ones. `git grep "Prototyping Remote"` finds them.
6. Nothing changes in the Fusion defaults. The `Remote_board` and `Test_piece_...` components stay as they are.

Done when: the Fusion scripts run from the new path, `git log` shows the whole history and the old path is gone from the repository.

## Stage 2: shared code in `fusion/common`

Fusion loads a script only from its own folder. Each script therefore adds `../common` to `sys.path` at its start.

Moved to `fusion/common`:

- module data and meshes: `modules/` (`modules.json`, `slot.json`, `*.stl`);
- geometry and calculations not tied to the remote: path outlines (`cavity_path`, `flip_path`, `item_radii`), the switch bed, the 14500 and AAA box beds, the strap, fillets and chamfers, channels and raised blocks;
- repeated Fusion body building: drawing paths, extrudes, fillets, the sample fitting appearance, mesh and STEP import, the settings window (built from the product's `DIALOG_*`), the final message box with the version.

`fusion/CyberBrickRemote` keeps only what belongs to the remote: `layout.py` with PARAMS, PREVIEW, the slot grid and the battery placement, and the script that builds the board from it.

The scripts in `scripts/` stay shared and get a product argument where needed (`check_stl.py`, `check_thin_top.py`, `cable_reach.py`, `preview_layout.py`).

Rules:

- **The remote must not change.** Before the move save a reference: the preview `previews/layout_remote.png`, the output of `check_thin_top.py` and the mesh of the board and test pieces from the preview calculation. Compare after the move. Then one Fusion run with the defaults and compare the STL with `Deska_ovladace.stl` of version z6 (the former name, now `Remote_board`) (`check_stl.py`, difference 0).
- The remote's `VERSION` changes only in its text (for example "2026-12 a, shared code"). The geometry stays z6.
- `CyberBrickStepExport` and `align_step.py` switch to the shared module data.

Done when: the remote comes out the same (comparison above) and a second script can load the shared parts without copying them.

**State 2026-11-30:** done and verified in Fusion. The board and the four test pieces generated by version 2026-12 a equal the exports of version z6 (`scripts/compare_stl.py`: surface deviation 0.0000 mm, same volume).

- `fusion/common` holds `cb_geometry.py` (geometry), `cb_fusion.py` (building in Fusion, sample fitting, settings window) and `modules/`.
- The remote loads its `layout.py` under its own name `layout_remote`, because Fusion runs all scripts in one Python and a second `layout.py` would be mixed up otherwise.
- Compared without Fusion: `scripts/trace_fusion.py` recorded the Fusion API calls for four assemblies. The record equals the one before the move, only the version text differs. `check_thin_top.py`, `cable_reach.py` and the image `layout_remote.png` (pixel by pixel) come out the same.
- The scripts in `scripts/` read the data from `fusion/common/modules`. The checks and previews take the product as their first argument (`scripts/product.py`).

## Stage 3: developing the remote control

No change to the shape verified by printing. Points to decide are marked.

1. **Controls for the sound module.** The truck configuration `Truck_with_Engine_Sound_Data.json` uses these controls:
   - L3 (left stick up and down): throttle;
   - L1 (left 3-position shoulder switch): ignition;
   - R1 (right shoulder stick): horn;
   - L2: automatic start of the receiver program;
   - K1 long press: manual start of the program.

   On the prototyping remote the 3-position switch corresponds to the XA010 rocker and a stick to a joystick. Add a sample fitting "Zvuk" (sound) to PREVIEW: a dual-axis joystick (L2, L3), a rocker (L1), a single-axis joystick or a button (R1), a button (K1) and a transmitter. With it a table of which module plugs into which transmitter port. **To decide:** whether the layout follows the real CyberBrick remote (left and right side) or any layout will do.
2. **`cable_reach.py` for both batteries.** It only looks at the first battery now.
3. **Sample fitting from STEP (ShowModules 2).** The procedure exists but nobody has run it yet. Run it after stage 2 and check the deviation is below 0.2 mm.
4. **The new "receiver slot" bed** (made for the platform, see stage 4) could be offered on the remote too, for example for a receiver on the desk while debugging. **To decide:** whether you want it on the remote.

## Stage 4: receiver board (sound module test platform)

**Decided 2026-12-01:** the product is called the **receiver**, the counterpart of the remote: a board with the receiver and the output parts (sound module, servos, motors, lights). Fusion script `fusion/CyberBrickReceiver`, component `Receiver_board`, script argument `receiver`.

A new script `fusion/CyberBrickReceiver` with its own `layout.py` (PARAMS, PREVIEW, DIALOG_*), component `Receiver_board`, test pieces `Test_piece_...` as on the remote.

**Inspiration:** [CyberBrick TestStation](https://makerworld.com/en/models/1540216-cyberbrick-teststation) on MakerWorld (by hargo). A 100 x 100 mm plate for all output parts of the kit: at the top four servos standing with pointers on their horns and the battery beside them, in the middle two LED hubs with RGB LEDs in slots, at the bottom two 030 motors in holders pushed into slots, the receiver between them and the switch on the right. The receiver and the LED hubs sit in screwless housings, a guide holds the cables. Looked at 2026-11-30, files not downloaded.

**Purpose:** the sound module runs on the desk with a receiver, a speaker and power, without a model. The platform is for debugging the firmware and the sound sets, measuring current, and the long power test (item "Long power test with the motor running" in the `CyberBrickSound` `roadmap.md`).

**Parts and beds** (items marked "to decide" are not confirmed yet):

| Part | Bed | Note |
|---|---|---|
| Receiver XA003 + XA004 | new "receiver slot": 29 x 30 mm, 4 holes for M2.5 at 23 x 24 mm, cavity under the board for the leads, raised blocks by CableGap | the S1 to S4, M1, M2 headers and the XH power input must stay reachable, power input from the switch |
| Sound module shield rev A | the same receiver slot | J1 and USB-C towards the platform edge so a PC cable can be plugged in; J2 towards the speaker box; LEDs visible from above |
| Speaker box 30 ml or 15 ml | cradle or round bed for the 46.7 mm cylinder, held firmly (hook-and-loop strap as for the battery, or a clamp) | speaker opening free; **decided 2026-12-01:** box only standing in a ring, the lying variant cancelled |
| Battery and switch | beds from the remote (14500 with the XA007 switch, or the AAA box) | **to decide:** type and count |
| Motors, servos and lights | beds or holders (decided 2026-11-30: the platform gets them) | motor on M1 / M2, servo on S1 to S3 (S4 is taken by the sound module), lights (LED hubs with RGB LEDs); power test with the motor running. Decided 2026-11-30: the counts are parameters as on the remote, defaults as on the TestStation |

**Layout and cables:**

- The cable from J1 to S4 is short: the receiver and sound module slots sit side by side with their connectors facing. The cable from J2 to the speaker box is at most 20 cm (IC007).
- The cables lie on the plate between the holders and take the shortest way (decided 2026-12-01, board concept see Procedure item 1).
- The Zero's USB-C points to the platform edge so a cable can be plugged in without removing the module. Boot/Reset must be pressable.
- The speaker box must not be covered and must not pass vibration to the boards. Decided 2026-12-01: the speaker box is isolated from the board, the material is not chosen yet (options in the open questions).

**Parameters** (proposal, named as on the remote):

| Parameter | Default | Meaning |
|---|---|---|
| Receivers | 1 | number of receivers, one for each transmitter: 1 or 2 (since 2026-12-02), each in its own row |
| SoundModules | 1 | number of sound modules 0 to 2, at most one per receiver, each next to its receiver; 0 = no sound module and no speaker box (decided 2026-12-01, at most 2 since 2026-12-02) |
| SpeakerBox | 30 | speaker box: 30 ml, 15 ml, 0 = bare speaker without a box; only with a sound module |
| Battery, Battery2 | 1, 0 | up to two batteries in the power row (since 2026-12-02), each 0 none (powered from USB), 1 = 14500 with its own switch, 2 = AAA box; two 14500 have two switches |
| Servos | 3 | number of servos 1 to 6: a receiver without a sound module takes 4 servos, with a sound module 3 (S4 is taken by the sound module), at most 6 on the board (since 2026-12-02); one row of servos per receiver, the servos shared out evenly; the settings window moves more servos back to what the receivers take |
| Motors | 2 | number of 030 motors in holders (M1, M2) |
| LedHubs | 2 | number of LED hubs with RGB LEDs |
| BoardThickness, RimHeight, RimWidth | 3, 7, 2.4 mm | thin base plate with a rim on top; the holders stand up from it; the rim is 7 mm high since 2026-12-03 (was 6) so that it is level with the battery and switch block (`TrayHeight` 10 mm), flat like the remote board |
| Clearance, ScrewHoleDiameter, strap and the rest of Manufacturing | as on the remote | the same values verified by printing |
| TestPiece | 1 | test pieces: receiver slot, servo block and motor holder (the motor discs are always made, one for each motor) |

**Sources:**

- **State 2026-11-30:** the receiver is in the module data as `RX` (`prepare_modules.py`): board XA004 29 x 30 mm, 2.7 mm holes at ±11.5 / ±12.0 mm, the same as the sound module shield, so both fit the same bed. According to the CAD the pin headers and connectors are above the board (up to 10.8 mm, pin tips) and the core XA003 hangs below it (10.7 mm). Confirmed 2026-11-30: the core XA003 really is below the board XA004. The receiver bed therefore needs a cavity of about 11 mm below the board (raised blocks as set by CableGap).
- **State 2026-11-30:** servos, motors and lights are in the module data (CAD downloaded by `download_cad.ps1`):
  - `SRV` 9g servo PG001/PG002: body 22.9 x 12.0 mm, tabs 32.5 mm, 2.3 mm thick. The frame has Z = 0 at the underside of the tabs and the shaft up (5.3 mm off the body centre). 16.3 mm of the body is below the tabs and 14.5 mm above them. The cable leaves at +X, 11 mm below the tabs.
  - `MOT` 030 motor LA024: can 15.5 mm with flats at 12 mm, length 18.6 mm. The shaft is 1.5 x 8.4 mm, and there are 25 mm of leads and the SH1.0 connector at the rear. The motor lies on a flat.
  - **Disc on the motor (approved 2026-12-01, instead of a wheel with gearbox):** a printed disc pressed straight onto the shaft of the 030 motor, to show the direction and speed of rotation. Diameter 24 mm, thickness 1.2 mm, hub 4.5 x 6 mm with a 1.4 mm hole for the 1.5 mm shaft (press fit, tune by a test print). Three spiral slots show the direction (turning, they seem to run inwards or outwards), one notch on the rim is the mark for counting turns (slow motion video, strobe, optical tachometer). Decided 2026-12-01: the motor always stands, the lying variant is cancelled (the `MotorStanding` parameter is gone). 1 = the motor stands shaft up in a raised block (`MotorBlockHeight` 20.5 mm), the disc lies flat on top and the leads go through the bottom of the block into a channel; 0 = the motor lies on a flat (a clip over the can), the disc stands upright in front of it and dips into a slot in the board about 7 mm deep. Parameters `Disc*` in `layout.py`, preview `python scripts/preview_motor_disc.py` (`previews/motor_disc.png`).
  - `LH` LED hub XA006: strip 28 x 6 mm with one 2.7 mm hole, parts up to 4.8 mm.
  - `LED` RGBW LED KB003: board 6 x 6 x 1 mm, 2.9 mm in total.

- receiver: official CAD (`resources/cad/cad_remote_control_receiver-xa003-xa004`), processed by `prepare_modules.py` into `fusion/common/modules`;
- sound module shield and speaker box: taken over by the script `scripts/import_sound.py` from the `CyberBrickSound` project into `resources/sound/` (see stage 5).

**Procedure:**

1. Layout preview (`scripts/preview_layout.py` for the platform) and approval. **State 2026-12-01:** the first proposal is done (`fusion/CyberBrickReceiver/layout.py`, `python scripts/preview_layout.py receiver`, image `previews/layout_receiver.png`). Rows from the front: power, the receiver with the sound module and speaker box, motors and LED hubs, servos. The default set is 134 x 166 mm (motors standing, state after the plate with a rim). Waiting for approval.
   **Decided 2026-12-01:** the servos stand in raised blocks (`ServoBlockHeight` 18 mm, the body below the tabs is 16.3 mm), the rest of the board stays 10 mm. The speaker box only stands in a ring (the lying variant and `SpeakerLying` cancelled 2026-12-01), no strap. The number of LEDs per hub is a choice of 1 to 4 (`LedsPerHub`, the LEDs of one hub in a 2 x 2 grid).
   **Decided 2026-12-01 (board concept, variant C):** the receiver board is a thin base plate (`BoardThickness` 3 mm) with a rim on top along the outline (`RimHeight` 6 mm, `RimWidth` 2.4 mm). Everything that holds the parts stands up from the plate, nothing is cut into it, so the cables lie on the plate between the holders. The cable lengths are not known, so they must take the shortest way: the layout is as compact as possible (`ModuleGap` 5 mm, `RowGap` 6 mm), the receiver is in the middle row. Holders (`holders()` in `layout.py`): the receiver and the shield on four posts 11.2 mm above the plate (the XA003 core below the PCB), the switch in the tray of the remote (see below), the battery in the tray of the remote (see below), the speaker box standing in a ring (`SpeakerRingHeight` 11 mm above the plate, 5 mm higher than before; the lying variant cancelled 2026-12-01), the servo in a block (`ServoBlockHeight` 17 mm above the plate) with a pocket, the tabs lie on top without screws, the cable slot open from the top down to the plate (the servo goes in with its cable from above; decided 2026-12-01), the motor standing in a tower (`MotorBlockHeight` 31 mm: below the can the end bell and connector 10.7 mm, the can on a ledge, a window for the cable to the front), the LED hub on two pads with the screw, the LED in a low frame with a gap for the cable. The strap over the battery and the speaker box runs through two slots in the plate next to the walls and a groove on the bottom. Section preview of the variants `python scripts/preview_receiver_concepts.py` (`previews/board_concepts.png`). **Refined 2026-12-01:** strap slots as on the remote (rounded outer corners, top edge chamfered `BatteryChamfer` 1 mm, the edge into the groove rounded `StrapRound` 0.8 mm). The battery tray is exactly the same as on the remote (decided 2026-12-01): a block on the plate as high as the remote board (`TrayHeight` 10 mm from the bottom) with the remote bed in it unchanged (for the 14500 following the pack cross-section, for the 3x AAA box plain, floor `FloorThickness` 1.2 mm above the groove), the strap slots, the groove on the bottom, chamfer and fillet; the Fusion script calls the same function `cb_fusion.battery_beds` as the remote. The height of the speaker ring is set by `SpeakerRingHeight` (formerly `BatteryWall`). The switch likewise: a block of the same height (`TrayHeight`) with the switch bed of the remote in it (recess `PcbRecess` 1.6 mm, the rounded cavity from `slot.json`, the screw hole, corners `BedRound`), the script calls `cb_fusion.switch_beds` as the remote does. The rounding of the convex edges above the plate (formerly `HolderRound` 0.4 mm) is cancelled 2026-12-02, the holder edges stay sharp. Since 2026-12-02 the battery and switch trays are shaped like the battery test piece of the remote: outer corners rounded by the wall radius (`HolderWall`); the top outer edge of both trays and of the speaker ring is chamfered by `EdgeChamfer` 1 mm, the edges of the beds and of the ring opening inside are not. Since 2026-12-03 all batteries and switches of the power row stand in one common block, like the beds in the remote board (`power_blocks()` in `layout.py`): the block fills the front of the board left, right and in front up to the rim (joined to it), at the back it ends behind the trays, no chamfer; the gaps between the batteries and switches are solid. The block is as high as the remote board (`TrayHeight` 10 mm) and level with the board rim (`RimHeight` 7 mm), as close to the remote as possible; the beds are the same as on the remote. Only the speaker ring stays chamfered. Like the battery tray, the servo blocks, motor towers and LED frames have their outer vertical edges rounded (wall radius `HolderWall` 2.4 mm), without a chamfer; so the LED frame wall is as thick as the other holders (was 1.2 mm). The speaker box has no strap (it cannot hold a standing box), only the ring holds it; only the battery keeps the strap. The posts of the receiver and the shield are, as on the remote, two raised blocks, left and right: two posts with screws joined by a bar under the PCB edge into one shape, open in front and at the back; the XA003 core hangs between the blocks (0.9 mm clearance checked on the CAD). The pads of the LED hub are one shape under the whole hub. The LED lies on a pedestal at the height of the connectors of the mounted hub (the PCB 5.5 mm above the plate), the holder is turned by 90 degrees, the cable gap faces the front. The receiver is turned by 180 degrees: the power connector at the back edge of the XA004 faces the row with the battery and the switch, the power cable runs on the plate by the shortest way (as the transmitters next to the switch on the remote). The sample fitting shows the sound module shield too (KiCad mesh `resources/sound/shield.stl`, only local, made by `scripts/import_sound.py`; since 2026-12-01 with the ESP32-S3-Zero board from the Waveshare STEP model, on its headers 2.5 mm above the sockets, the bottom of the Zero board 12.6 mm above the bottom of the shield) and the LED hub turned by 90 degrees; the motor stands in its tower, shaft up (mesh `MOT_standing.stl` without the free wires, made by `scripts/prepare_modules.py`); the servos carry a horn (`ServoHorn`: none, straight, cross, single-sided; meshes from the Bambu CAD); the speaker box stands in its ring with the cap screwed on, the cable hole towards the sound module (meshes from CyberBrickSound in `resources/sound`).
2. Receiver slot test piece, print and try with both the shield and the receiver. **State 2026-12-01:** the Fusion script `fusion/CyberBrickReceiver/CyberBrickReceiver.py` (version 2026-12 a) builds the board outline with the receiver positions and the test pieces. Position: the receiver or shield board lies on four corner posts `CableGap` above the top face (the cable runs under it), the XA003 core reaches into a cavity 6.7 mm deep, M2.5 screws go into the posts; the posts keep 0.9 mm from the core. Discs: exactly one for each motor (component `Motor_discs`, hole `DiscHole`), for the manufacturing tolerance of the hole optionally three test discs `DiscHoleTest` with the hole `DiscHole` − / 0 / + `DiscHoleStep` (0.1 mm), marked by 1 / 2 / 3 bumps (procedure in the manual); printed flat with the hub up. Verified without Fusion (`scripts/trace_fusion.py receiver`), waiting for a Fusion run and a test print. The beds of the battery, speaker box, servos, motors and LEDs come in the next version. **State 2026-12-01, version 2026-12 b:** the script builds the whole board in concept C (thin plate with a rim and holders) and the test pieces of the receiver position, the servo block, the motor holder, and the motor discs; verified without Fusion (`trace_fusion.py receiver`, four sets), waiting for a Fusion run and a test print.
3. The whole platform in Fusion, checks `check_stl.py` and `check_thin_top.py`, print.

Done when: the printed platform holds the receiver, the sound module, the speaker box and power, the cables run on the plate by the shortest way, USB-C and Boot/Reset can be used and the module plays according to the remote.

## Stage 5: link with the CyberBrickSound project

- In `CyberBrickSound` the platform is mentioned in `docs/roadmap.md` (test fixture) and in `hardware/README.md` as a link to this project, not as a copy.
- The sources are taken over by a **copy script `scripts/import_sound.py`** (decided 2026-11-30, instead of a git submodule). The script reads the `CyberBrickSound` project from the sibling folder (`..\CyberBrickSound`, another path can be given as an argument) and writes into `resources/sound/`:
  - from `hardware/shield/shield.kicad_pcb`: the board outline, the holes and the positions and directions of J1, J2, the Zero's USB-C and the Boot/Reset buttons, saved as `shield.json`;
  - a STEP export of the shield through `kicad-cli` (as `tools/make_shield_3d_kicad.py` does), and from it an STL for the sample fitting and the part heights above and below the board;
  - from `hardware/speaker_box/`: the speaker box dimensions from `speaker_box.scad` (diameter, 15 and 30 ml heights, cap, cable hole position) into `speaker_box.json`, and the STLs of the box and the cap;
  - `SOURCE.md`: where the sources come from, the `CyberBrickSound` commit hash, the date and the CERN-OHL-S-2.0 licence.
- The copied data (`shield.json`, `speaker_box.json`, `SOURCE.md`) are in this project's git, so the project works without the sibling folder too. The STL meshes of the shield and the speaker box are local only, like all 3D models (decided 2026-11-30), and the same script makes them. After a change of the shield (rev B and later) or the speaker box, run the script again and the changes show in `git diff`.
- **State 2026-11-30:** `scripts/import_sound.py` is done. It took the shield rev A (commit `9607f06` of `CyberBrickSound`): board 29 x 30 x 1.6 mm, 2.7 mm holes 23 x 24 mm apart, J1 and the USB-C of the Zero at the top side, J2 at the bottom, the shield parts reach 10.1 mm above the bottom of the board and 1.5 mm below it. The Zero lies in the sockets 10.1 to 11.1 mm above the bottom of the shield. The Zero thickness, the USB-C size and the band of the Boot and Reset buttons are typical values, not data from the sources. Speaker box: diameter 44.4 mm (thread 46.8 mm), height 39.2 mm (15 ml) and 53.8 mm (30 ml), 10.3 mm more with the cap.
- The files in `resources/sound/` are not edited by hand. Values not found in `CyberBrickSound` (for example clearances) belong in the platform PARAMS, not in the copied files.
- **Decided 2026-11-30:** this project's hardware takes the licence of the `CyberBrickSound` hardware, CERN-OHL-S-2.0 (`LICENSE_HARDWARE`, Licence section of the README). **Decided 2026-12-01:** the helper scripts are under GNU GPL v3 or later (`LICENSE`) and the documentation under CC BY-SA 4.0 (`LICENSE_DOCS`), the same as in `CyberBrickSound`. **Decided 2026-12-08:** simplified to two licences: all code including the Fusion scripts (`fusion/`) under GNU GPL v3 or later, the documentation, pictures and printed parts (STL, 3MF) under CC BY-SA 4.0. Reason: the "hardware" of this project is code that generates the geometry, and copyright barely protects a printed functional part, so a separate hardware licence added nothing. `LICENSE_HARDWARE` (CERN-OHL-S-2.0) stays only for the sources taken from `CyberBrickSound` (`resources/sound/`).

## Open questions

1. Parts of the platform: battery, switch, one or two speaker boxes; number and types of motors, servos and lights (that the platform has them is decided).
2. What to isolate the speaker box from the board with. Decided 2026-12-01: it is isolated, the box stands (the lying variant cancelled); the material is not chosen yet. Options: for example rubber (grommets or feet), a printed TPU 95A ring or pad (can be made parametrically with the board), foam tape (EVA, neoprene), felt, Sorbothane pads.
3. The remote's "Zvuk" sample fitting: laid out like the real CyberBrick remote, or any layout.
4. Receiver slot on the remote too.
5. Licences: settled 2026-12-01, simplified 2026-12-08 (code GPL v3 or later, the rest CC BY-SA 4.0; sources from `CyberBrickSound` CERN-OHL-S-2.0).
