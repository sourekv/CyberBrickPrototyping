# CyberBrick remote control

[Česky](MANUAL_CS.md) | English | Project overview: [README.md](README.md#english)

A parametric remote control base board for Bambu Lab CyberBrick modules, built from identical slots. Inspired by the board by MalcTheOracle (`resources/PrototypingRemote_OneButtonRocker.3mf`).

Names of the Fusion components, bodies, sketches and features are English since 2026-12-02 (for example `Remote_board`, `Test_piece_Slot`, `Sample_fitting`). Designs generated before keep their old Czech names until they are generated again. Since 2026-12-03 everything else in the project is English too (file names, code comments, script output, preview images); only the Czech documentation (`*_CS.md`) stays Czech. The renamed files: `fusion/common/modules/modules.json` and `slot.json` (formerly `moduly.json` and `pozice.json`), the previews in `previews/` and the local meshes `MOT_standing.stl` and `SRV_horn_*.stl`; `scripts/rename_files_en.py` lists them all. Local meshes made before should be renamed by that script or made again by `scripts/prepare_previews.py`.

## How it works

- The board is a grid of identical **slots**. Any of these modules can be screwed into any slot: dual-axis joystick XA011, single-axis joystick XA009, button XA008, three-position rocker XA010 or transmitter XA003 + XA005.
- Each module sits at its own offset in the slot so that its holes hit a common set of 9 holes. The module is fastened with M2.5x6 screws (AA050) directly into the board.
- A slot has a shallow recess for the PCB and below it one continuous cavity with all corners rounded (1 mm top left, 1.5 mm elsewhere): straight sides left and right, one step on the right around the joystick and button pins, open into the recess at the top, reaching under the transmitter at the bottom. The cavity holds the pins of all modules. The material around it forms the recess ledge and the blocks with the screw holes, with at least 1 mm around each hole. The shape is in `scripts/prepare_slot.py` (CAV_POLY), and the script checks it.
- The outer corners of the slot and switch recesses are rounded (BedRound 3 mm). Where a PCB corner is close, the radius shrinks by itself: 2.5 mm at the bottom of a slot, 0.6 mm on the left of the switch. `scripts/prepare_slot.py` computes this from the real PCB outlines, preview `previews/bed_corners.png`. Where channels cross, the corners of the screw blocks have the same radius as the recess corner; where the cavity opens into a channel they are rounded 1.5 mm. All channel corners are rounded: the ends at the grid edge with 3 mm (channels above and below the grid 2.75 mm). Where a channel end lies on the edge of a slot recess, the corner is rounded only below the recess (the fill is flush with the top of the blocks) and the straight recess edge stays at the top, otherwise a thin blade would remain. Recess corners lying right on a channel edge are sharp (rounding would leave a thin blade); the crossing rounding rounds the block corner there. `scripts/check_thin_top.py` looks for thin spots at the top and below the recesses.
- Cables: the gaps between slots are cut out entirely as channels (no thin walls), the vertical ones only between the lowest and the highest row channel. The slot cavity opens up and down into a channel (the top row into the channel above the grid, the bottom row into the one below it). The PCB rests on the blocks with the holes and is held by the screws. Above and below the grid a channel runs across the full grid width, the lower one is a shaft for the power cables and connectors filling the whole gap above the batteries and switches (PowerRowGap 20 mm), with a wall towards their beds (1.5 mm, at the strap slots 2.5 mm with the chamfer). Those have no channels; the battery and switch cables run over the top (the switch connectors are on its upper side).
- Raised blocks under the modules (CableGap 4.5 mm): the blocks with the holes left and right of the cavity are raised continuously up to the module PCB, which lies on them 4.5 mm above the top surface of the board. Below the module the cavity in the middle of the slot stays open, up and down into the channels. So the power cable from the switch to the transmitter runs below the modules lengthwise through the cavities and the bottom slots can be fitted; the module pins reach only about 3 mm below the module PCB into the cavity. The convex vertical corners of the blocks are all rounded the same, 3 mm (BedRound), also where the cavity opens into a channel. Where the edge is continuous (a channel or the cavity on both sides), the rounding runs down to the channel floor; where the block meets the solid board margin, only above the top surface. The rounded channel end at a block corner goes up to the top surface of the board (without the raised blocks it ends one recess depth lower). A 1 mm wall remains around the holes. The cavity is then always open up and down: a channel runs below the grid also on a board without batteries and on the Pozice test piece. CableGap 0 = PCBs in the recess as before.
- The final message of the script shows the script version. If it does not match the latest change, Fusion ran an older loaded copy: stop the script or restart Fusion and run it again.
- The power switch XA007 and the batteries have their own beds in one row below the slots (closer to the user), the switch right next to the battery. Batteries are set per side: BatteryLeft and BatteryRight, each 0 = none, 1 = 14500, 2 = 3x AAA box. Two 14500 batteries each have their own switch and strap: the batteries at the left and right edges, the switches between them; the right group is mirrored (switch turned by 180 degrees, screw hole on the left). So each transmitter has its own power supply. The 3x AAA box has a built-in switch, so there is no switch bed next to it. For example BatteryLeft 1 and BatteryRight 2 = 14500 with switch on the left, AAA box on the right. If only one side is set, the battery is centred.
- Like a slot, the switch bed has one cavity below the PCB: a rectangle with rounded corners (14.1 x 29.6 mm, radius 1.5 mm). The screw hole is in solid material to the right of the cavity, with 1.15 mm left around it.
- The battery is held by a velcro strap (14 mm wide, about 1 mm thick). It runs over the battery, down through two 2 x 15 mm slots right next to the long sides of the bed (they reach 2.5 mm into the bed, where the bed arc meets them at about 45 degrees, so no thin rib remains; outer corners rounded). The battery row is far enough from the grid to leave a 2.5 mm wall between the slot and the channel (1.5 mm after the chamfer). Under the board the strap runs in a 1.5 mm deep groove. The edge where the strap bends from the slot into the groove is rounded (0.8 mm), so the board lies flat. Because of the groove, the bed floor is 1.5 mm higher (2.7 mm). The Strap parameter turns it off. The top edge of the battery bed and the strap slots is chamfered 1 mm (BatteryChamfer).
- The 14500 bed follows the battery cross-section like the MalcTheOracle board: a flat floor with arcs on the sides of the battery corner radius (7.37 mm) plus clearance, straight ends. The 3x AAA box has a rectangular bed for the body only (62.9 x 37 mm plus clearance), centred on the body; a lone box (without a switch) sits in the middle of the free space between the other group and the board edge. The box lies upside down so its built-in switch is on top, and is turned with its cable towards the board centre (towards the switch and the transmitters); the cable runs over the board.
- A slot is 34.6 x 32.1 mm. The default board (4 x 3 slots for 4 joysticks, 4 buttons, 2 rockers and 2 transmitters, two 14500 batteries with switches) is 177 x 178 x 10 mm (with one battery 169 x 178 mm, with a 14500 and an AAA box 169 x 183 mm), without the raised blocks under the modules.
- The sample fitting has the transmitters in the bottom row right above the switch and the battery so the power cable is short (from the switch to the nearer transmitter about 16 mm along the edges, to the other one 58 mm; the battery lead is 108 mm). Computed by `scripts/cable_reach.py`.

Where to place each module (offset of the PCB centre from the slot centre, X to the right, Y away from the user):

| Module | Offset (mm) | Holes used (mm) |
|---|---|---|
| Joystick (both types) | 0 / +2.5 | (-14; 0), (14; 0) |
| Button | +2.5 / 0 | (-9; 0), (14; 0) |
| Rocker | 0 / +4.25 | (-10.5; 6.5), (10.5; 6.5) |
| Transmitter | 0 / 0 | (±14; ±12.5) |

## Running in Fusion

1. Utilities > Add-Ins > Scripts and Add-Ins > + icon (Create/Link) > choose the folder `fusion/CyberBrickRemote`. The folder `fusion/common` (shared code and module data) is not linked; the script loads it by itself, it must stay next to it.
2. Run the script `CyberBrickRemote`. A settings window opens: at the top Assembly (slots, left and right battery, switches, sample fitting, test pieces), below it the collapsed groups Manufacturing and Dimensions and shape. Hovering over an item shows its description. The Generate button creates a new design. The window, the descriptions and the final messages of the scripts are in English only (since 2026-12-02); so are the names of the Fusion components, bodies, sketches and features (`Remote_board`, `Board`, `Test_piece_...`).
3. Changes: run the script again while the generated design is active. The window offers its values; change what is needed and Generate. In an empty design it offers the defaults from `layout.py`. The values are also stored in the design as parameters (Modify > Change Parameters).
4. Components: `Remote_board` (remote board, body `Board`), test pieces `Test_piece_...` and `Sample_fitting` (sample fitting, a preview of the parts only, orange, do not print). The sample uses simplified meshes from STL (fast and small); with ShowModules 2 bodies from STEP.
5. Printing: right click on the body `Board` > Save As Mesh.
6. Test pieces: the script creates a separate piece for each part used on the board, each type once: `Test_piece_Slot` (slot: screw holes and PCB clearance, 45 x 53 mm, with CableGap 0 45 x 48 mm), `Test_piece_Switch` (switch, 31 x 43 mm), `Test_piece_Battery_14500` (bed with strap, 62 x 39 mm) and `Test_piece_Box_AAA` (74 x 48 mm). Component and body have the same name, they lie in a column to the right of the board and use the same parameters. Printing: right click on the body > Save As Mesh, file name the same as the body (`check_stl.py` finds all `Test_piece*.stl`). TestPiece 0 = no test pieces, TestPiece 2 = all four pieces, even when the part is not on the board (for example the AAA box for a board with two 14500 batteries).
7. Sample fitting from STEP (ShowModules 2), once beforehand: the Bambu STEP files have a different origin and orientation than the STL files the board was computed from. Therefore:
   1. In Fusion add and run the script `fusion/CyberBrickStepExport` (as in step 1). It imports the STEP of each module and saves it as STL to `resources/step_stl` (a few minutes, it opens and closes temporary designs).
   2. Run `python scripts/align_step.py`. It matches each STEP to the original STL and writes the transform to `fusion/common/modules/modules.json`; it prints the deviation (should be below 0.2 mm).
   3. Run `CyberBrickRemote` and choose Sample fitting: STEP bodies (exact) in the window. Modules without a transform are inserted as meshes and the final message lists them.

## Test piece holes and modules

The pieces are oriented in print as on the board: X to the right, Y away from the user (the top edge of the piece is farther from the user). The hole map of the Pozice piece is in `previews/test_piece_holes.png` (made by `scripts/preview_test_holes.py`; labels in Czech: vysílač = transmitter, kolébka = rocker, tlačítko = button, dutina = cavity).

![Hole map of the Pozice test piece](previews/test_piece_holes.png)

**Test piece Pozice (slot)** (`Test_piece_Slot`): a shallow PCB recess, below it the cavity for the module pins (vertical strip in the middle, with a step on the right) and 9 holes for M2.5 screws. Coordinates are from the slot centre in mm, letters top to bottom and left to right:

| Hole | Position (X; Y) | Module |
|---|---|---|
| A | (-14; 12.5) | transmitter XA003 + XA005 |
| B | (14; 12.5) | transmitter |
| C | (-10.5; 6.5) | rocker XA010 |
| D | (10.5; 6.5) | rocker |
| E | (-14; 0) | joystick XA011 and XA009 |
| F | (-9; 0) | button XA008 |
| G | (14; 0) | joystick and button (shared hole) |
| H | (-14; -12.5) | transmitter |
| I | (14; -12.5) | transmitter |

A module is screwed into the slot like this:
- transmitter: the 4 corner holes A, B, H, I, the PCB sits in the middle of the recess;
- joystick: E and G, PCB shifted 2.5 mm away from the user;
- button: F and G, PCB shifted 2.5 mm to the right;
- rocker: C and D, PCB shifted 4.25 mm away from the user.

With CableGap above 0 the Pozice piece has the blocks with the holes raised up to the module PCB and the holes start at their top.

The test piece checks:
- the screw holes (ScrewHoleDiameter): an M2.5 screw must go in and hold;
- the recess clearance around the PCBs (Clearance): the tightest is the transmitter, which fills the whole 34 x 31 mm recess;
- the cavity: the pins of all modules fit in it.

**Test piece Vypínač (switch)** (`Test_piece_Switch`):
- recess for the XA007 PCB, connectors on top;
- below the recess a 14.1 x 29.6 mm cavity for the pins;
- one M2.5 screw hole to the right of the cavity (7.25 mm from the recess centre).

On the board the right group is mirrored, there the hole is on the left.

**Test piece Baterie 14500 (battery)** (`Test_piece_Battery_14500`):
- a bed following the battery cross-section;
- above and below the bed (along the long sides) two through slots 2 x 15 mm for the velcro strap (StrapSlot, StrapWidth);
- on the bottom a 1.5 mm deep groove joins them (StrapDepth).

There is no screw hole. It checks that the battery fits the bed and the strap passes through the slots and the groove without the piece rocking on the table.

**Test piece Box AAA** (`Test_piece_Box_AAA`):
- a rectangular bed for the body of the XA012 box (62.9 x 37 mm plus clearance), no screw holes;
- like the 14500, two strap slots above and below the bed and a groove on the bottom;
- the box goes in upside down (built-in switch on top), the cable runs over the board.

It checks that the box fits the bed and the strap holds it.

**Printing the strap groove:** the groove is as wide as the slots (15 mm) and has the same shape at its ends, so the slot walls run straight down from the top to the bed plate without an overhang. The groove ceiling (1.5 mm above the bed plate, about 15 x 33 mm) prints as a bridge over air. It rests on both sides of the groove, 15 mm apart, and its ends open into the strap slots. The slicer bridges it without supports; no supports are needed under it. The rounded edge at the slots (StrapRound) is a small overhang of up to 0.2 mm.

## Receiver: motor discs and hole tolerance

The `CyberBrickReceiver` script makes exactly one disc for each 030 motor next to the receiver board (component `Motor_discs`, bodies `Disc_1`, `Disc_2`, ...). The disc is pressed onto the 1.5 mm shaft, the hole has the default diameter `DiscHole` 1.4 mm. Print flat, hub up: right click on the body > Save As Mesh.

How firmly the disc holds on the shaft depends on the printer (small holes come out smaller). So the Manufacturing group has the option **Test discs (hole tolerance)** (`DiscHoleTest`):

1. Tick the test discs and Generate. Next to the motor discs a component `Test_discs` appears with three discs with the hole `DiscHole` − step, `DiscHole` and `DiscHole` + step (step `DiscHoleStep`, default 0.1 mm, so 1.3 / 1.4 / 1.5 mm). The discs are marked by 1 / 2 / 3 bumps near the rim opposite the notch (1 = smallest hole), the final message lists the diameters.
2. Print them and push them onto the motor shaft. The right one goes on by hand and does not slip while the motor runs.
3. Enter its hole diameter into `DiscHole` (Manufacturing group), untick the test discs and generate again. If none fits, move `DiscHole` by one step towards the better one and repeat, or make the step smaller.

## Meshes for the sample fitting

The sample fitting (ShowModules 1) puts simplified meshes of the parts on the board. **The meshes are neither in git nor in the download package; everyone makes them with one script (in the cloned repository or in the unpacked package, on Windows, macOS or Linux):**

```
python scripts/prepare_previews.py
```

It needs Python 3 with the packages in `scripts/requirements.txt` (`pip install -r scripts/requirements.txt`); git is not needed. On macOS type `python3` and `pip3` instead of `python` and `pip`.

The script can be run again, it downloads only what is missing. In turn it:
1. downloads the Bambu module CAD (`scripts/download_cad.py`) and makes the module meshes from it (`scripts/prepare_modules.py`, `fusion/common/modules/*.stl`), including the three servo horns (straight, cross, single-sided) mounted on the shaft;
2. downloads the sources of the [CyberBrickSound](https://github.com/sourekv/CyberBrickSound) project at the version (commit) named in `resources/sound/SOURCE.md` to `resources/sound/source/`, so the meshes match the project data;
3. downloads the Waveshare ESP32-S3-Zero model (STEP) to `resources/sound`;
4. makes the mesh of the sound module shield with the Zero board and the speaker box meshes (`scripts/import_sound.py --meshes-only`, the data in git stay as they are). The shield mesh needs KiCad 8 or newer (`kicad-cli`; the script finds it in the usual install on Windows and macOS, otherwise through the `KICAD_DIR` variable); without it the script leaves it out and says so, the rest of the sample fitting works.

The servo horn in the receiver sample fitting is chosen by **Servo horn (sample)** (`ServoHorn`) in the Assembly group: none, straight (default), cross, single-sided. The horn is only in the sample fitting, it does not change the board.

Without the meshes the whole board is still generated, only the sample fitting stays empty and the final message lists what is missing.

**Why the meshes are not in git:** they are third-party models we have no right to pass on, not even under this project's licence:
- the CyberBrick module CAD and the meshes derived from it belong to Bambu Lab and are subject to its terms; Bambu publishes them for download on its wiki, not for redistribution;
- Waveshare publishes the ESP32-S3-Zero model without a stated licence;
- the shield mesh also contains 3D models of parts from the KiCad libraries and the Zero board.

So the repository holds only scripts and data (JSON), and the meshes are made locally from the original sources. This holds for all 3D models in the project: STL, STEP and 3MF do not go into git (`.gitignore`).

## Parameters

The default values of the Manufacturing group (screw holes, clearance, strap) were verified by printing a full board on 30 Nov 2026: the modules, the switch and the battery with the strap fit without changes. The Box AAA test piece (TestPiece 2) was verified by print the same day: the AAA battery box fits correctly. The Pozice test piece with raised blocks (CableGap 4.5 mm, version z6) is verified as well: the power cable passes through the cavity below the module and the screws hold in the blocks.

| Parameter | Default | Meaning |
|---|---|---|
| SlotColumns | 4 | number of slot columns |
| SlotRows | 3 | number of slot rows |
| SwitchCount | 1 | number of switches next to each 14500 battery (the AAA box has a built-in switch) |
| PowerRowGap | 20 mm | gap between the battery and switch beds and the bottom row of slots; all of it is a shaft for the power cables and connectors, with a wall towards the beds; at least ModuleGap |
| CableGap | 4.5 mm | gap below the module PCBs in the slots for a cable run over the top; the blocks with the holes are raised up to the module PCB, the cable runs below the module through the cavity, 0 = PCBs in the recess |
| BatteryLeft | 1 | battery on the left: 0 none, 1 = 14500 7.4 V PC003 (with switch XA007), 2 = 3x AAA box XA012 (built-in switch) |
| BatteryRight | 2 | battery on the right, mirrored: 0 none, 1 = 14500, 2 = 3x AAA box; if only one side is set, the battery is centred |
| BoardThickness | 10 mm | board thickness |
| FloorThickness | 1.2 mm | thinnest floor under the cavities and the battery |
| PcbRecess | 1.6 mm | depth of the PCB recess |
| Clearance | 0.3 mm | clearance around the PCBs and the battery |
| BedRound | 3 mm | corner radius of the slot and switch recesses (smaller where the PCB needs it), and likewise of the outer corners of the walls between channels and of the channel ends (0 = sharp) |
| Ledge | 1.2 mm | recess ledge the PCB rests on above the cavity |
| BossDiameter | 6 mm | boss under a mounting hole (reduced in the slot where it would hit the pins) |
| ScrewHoleDiameter | 2.2 mm | hole for an M2.5 screw (the screw cuts its thread into the plastic) |
| ScrewHoleDepth | 6 mm | screw hole depth |
| CavityMargin | 0.6 mm | reserve below the pins in the cavity (the cavity depth follows the transmitter, 6.8 mm) |
| ModuleGap | 7 mm | gap between slots and beds (a channel runs in it) |
| Passages | 1 | 1 = cable channels across the whole gaps with the cavities open into them, 0 = no channels |
| ChannelWidth | 4 mm | the channels above and below the grid are ModuleGap / 2 + ChannelWidth / 2 wide, the wall to the battery and switch beds is (ModuleGap - ChannelWidth) / 2 |
| EdgeMargin | 5 mm | board margin |
| RectOutline | 1 | board outline: 1 = rectangle with rounded corners, 0 = hull of the modules with chamfered corners |
| EdgeChamfer | 1 mm | chamfer of the top and bottom outer edge of the board, 0 = none |
| ShowModules | 1 | sample fitting: 0 = board only, 1 = simplified meshes (fast), 2 = bodies from STEP (exact, for collision checks; prepare once, see Running in Fusion step 7) |
| Strap | 1 | 1 = velcro strap over the battery (slots next to the bed and a groove on the bottom), 0 = no strap |
| StrapWidth | 14 mm | strap width (the slot is 1 mm longer) |
| StrapSlot | 2 mm | strap slot width |
| StrapDepth | 1.5 mm | depth of the strap groove on the bottom of the board; the battery lies this much higher |
| BatteryChamfer | 1 mm | chamfer of the top edge of the battery bed and the strap slots, 0 = none |
| StrapRound | 0.8 mm | radius of the edge where the strap bends into the groove, 0 = none |
| TestPiece | 1 | test pieces to the right of the board: 0 = none, 1 = a separate piece for each part used on the board (each type only once), 2 = all pieces (slot, switch, 14500 battery, AAA box), even those not on the board |

## Scripts

| Script | What it does |
|---|---|
| `scripts/prepare_previews.py` | prepares all meshes for the sample fitting, also in the unpacked package (see Meshes for the sample fitting) |
| `scripts/download_cad.py` | downloads the CAD models of the parts from the Bambu wiki to `resources/cad` |
| `scripts/measure_parts.py` | dimensions of the part STLs |
| `scripts/analyze_pcbs.py` | PCB outlines and holes (`resources/pcb_analysis.json`) |
| `scripts/prepare_modules.py` | module data and simplified previews to `fusion/common/modules` (shared by all products) |
| `scripts/common_slot_search.py` | searches module offsets for a common hole set |
| `scripts/common_slot.py` | check of the common slot, image `previews/common_slot.png` |
| `scripts/prepare_slot.py` | common slot data `fusion/common/modules/slot.json` (holes, slot cavity, switch cavity) |
| `scripts/find_connectors.py` | lists module bodies, finds connectors |
| `scripts/preview_slot_posts.py` | image of the slot cavity and the switch bed `previews/slot_posts.png` |
| `scripts/preview_boss_options.py` | comparison of boss variants `previews/boss_options.png` |
| `scripts/preview_bed_corners.py` | recess corner radii against the PCB outlines `previews/bed_corners.png` |
| `scripts/cable_reach.py` | battery lead length and distances to the switch and the transmitters |
| `scripts/check_stl.py` | check of the Fusion export: dimensions, closed mesh, thin spots in sections |
| `scripts/check_thin_top.py` | looks for thin spots (below 0.8 mm) at the top and below the beds, on the board and the test pieces |
| `scripts/check_sketch_profiles.py` | checks that the channel sketches do not close extra areas (simulation of Fusion profiles) |
| `scripts/preview_battery_bed.py` | section through the battery bed `previews/battery_bed.png` |
| `scripts/ref_battery_bed.py` | analysis of the battery bed in the reference board `previews/battery_reference.png` |
| `fusion/CyberBrickStepExport` | Fusion script: saves the module STEP files as STL to `resources/step_stl` (for ShowModules 2) |
| `scripts/align_step.py` | matches STEP to STL, writes the STEP transform into the board frame (`step_to_board`) |
| `scripts/preview_modules.py` | image of the modules `previews/modules.png` |
| `scripts/preview_layout.py` | image of board layouts `previews/layout_remote.png`; with the argument `receiver` the layouts of the receiver board `previews/layout_receiver.png` (drawn by `scripts/preview_receiver.py`) |
| `scripts/preview_motor_disc.py` | the disc for the shaft of the 030 motor and sections of the motor holders on the receiver board (tower, standing motor) `previews/motor_disc.png` |
| `scripts/preview_receiver_concepts.py` | section of three concepts of the receiver board (solid board, cables below, cables on top) `previews/board_concepts.png` |
| `scripts/preview_test_holes.py` | hole map of the Pozice test piece and the modules for each hole `previews/test_piece_holes.png` |
| `scripts/mesh_info.py` | mesh dimensions from a 3MF |
| `scripts/product.py` | list of products for the scripts; the checks and previews take the product as their first argument (`remote` = the remote, default) |
| `scripts/import_sound.py` | copies the sound module shield and speaker box from `..\CyberBrickSound` to `resources/sound` (JSON in git, STL local only); the ESP32-S3-Zero board is added to the shield mesh from the Waveshare STEP model, downloaded once by hand to `resources/sound/ESP32-S3-Zero_v2.stp` ([link](https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero_v2-138eb3753cf14afa3252058c380ca416.stp), ignored by git) |
| `scripts/compare_stl.py` | compares two Fusion exports (dimensions, volume, largest surface deviation) |
| `scripts/trace_fusion.py` | runs a Fusion script without Fusion and records the API calls; two records before and after a code change must be equal; the argument `receiver` for the receiver board |
| `scripts/rename_script_folders.py` | renames the Fusion script folders to `CyberBrickRemote`, `CyberBrickReceiver`, `CyberBrickStepExport` (once, 2026-12-01); then remove the scripts in Fusion and add them again |
| `scripts/rename_project.ps1` | renames the project folder to `CyberBrickPrototyping` and copies Claude's memory (once, done; steps in `DEVELOPMENT_SPEC_EN.md`, stage 1) |

The module meshes `fusion/common/modules/*.stl` are derived from the Bambu CAD, so they are not in git. `scripts/prepare_previews.py` makes them together with the sound module meshes (see Meshes for the sample fitting); without them the sample fitting from meshes (ShowModules 1) is not inserted.

Order after a data change: `prepare_modules.py`, then `prepare_slot.py`; for the STEP sample also `CyberBrickStepExport` in Fusion and `align_step.py`.

How to request changes: [CHANGE_REQUESTS_EN.md](CHANGE_REQUESTS_EN.md). How to fill in `layout.py` (default parameters and sample fitting): [LAYOUT_EDITING_EN.md](LAYOUT_EDITING_EN.md).
