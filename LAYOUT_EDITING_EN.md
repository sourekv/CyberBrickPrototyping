# How to fill in layout.py

[Česky](LAYOUT_EDITING_CS.md) | English

The file `fusion/CyberBrickRemote/layout.py` sets the default board assembly. Only two places in it are edited by hand: **PARAMS** (default parameter values) and **PREVIEW** (which module the sample fitting puts into which slot). The rest of the file is computation; do not change it. The geometry shared with the other products (beds, cavities, channels, strap) is in `fusion/common/cb_geometry.py` and the module data in `fusion/common/modules`.

## When a change in layout.py takes effect

Usual assembly changes are made in the **window** the script opens when it starts (Assembly, Manufacturing, Dimensions and shape; the window is in English only). The window is prefilled with the values of the **active design**; it uses the values from `layout.py` only for a parameter that is not in the design yet (for example in an empty design).

- **Changing the assembly:** leave `layout.py` alone, run the script in Fusion (with the generated design active), change the values in the window, Generate.
- **Different defaults for good:** change `layout.py`, open a new empty design in Fusion (File > New Design) and run the script; the window offers the new defaults.
- **Window labels** (names, list texts, groups) are in `layout.py` in `DIALOG_LABELS`, `DIALOG_CHOICES` and `DIALOG_GROUPS`, the descriptions shown on hover in `PARAMS`; all in English.

## PARAMS

Each line has the form:

```
"Name": (default_value, "unit", "description"),
```

Change only the **default value** (the first number). Do not change the name or the unit; the description is shown in the window when hovering over the item.

Values without a unit are whole numbers (counts and choices); values with `"mm"` are millimetres with a decimal point (`2.2`, not `2,2`).

### Assembly

| Parameter | Meaning | Values |
|---|---|---|
| SlotColumns | number of slot columns | 1 or more |
| SlotRows | number of slot rows | 1 or more |
| BatteryLeft | battery on the left | 0 none, 1 = 14500 7.4 V (with switch), 2 = 3x AAA box (built-in switch) |
| BatteryRight | battery on the right, mirrored | 0 none, 1 = 14500, 2 = 3x AAA box; if only one side is set, the battery is centred |
| SwitchCount | switches next to each 14500 battery | usually 1; the AAA box gets no switch, it has a built-in one |
| PowerRowGap | gap above the batteries and switches | in mm, default 20; all of it is a shaft for the power cables and connectors |
| CableGap | gap for a cable below the modules | in mm, default 4.5; the blocks with the holes are raised up to the module PCB, the cable runs below the module through the cavity; 0 = PCBs in the recess |
| TestPiece | test pieces next to the board | 0 none, 1 = a separate piece for each part used on the board (each type only once), 2 = all pieces, even those not on the board |
| ShowModules | sample fitting | 0 no, 1 = simplified meshes (fast), 2 = bodies from STEP (exact, for collision checks; prepare once, see MANUAL_EN.md, Running in Fusion step 7) |

Examples:

| I want | Set |
|---|---|
| two 14500 batteries, each with a switch | BatteryLeft 1, BatteryRight 1 |
| 14500 with switch on the left, AAA box on the right | BatteryLeft 1, BatteryRight 2 |
| one 14500 battery in the middle | BatteryLeft 1, BatteryRight 0 |
| two AAA boxes, no switch | BatteryLeft 2, BatteryRight 2 |
| smaller board, 3 x 2 slots | SlotColumns 3, SlotRows 2 |

### Manufacturing (from the test print)

| Parameter | When to change |
|---|---|
| ScrewHoleDiameter | the M2.5 screw is too tight: increase by 0.1; it does not hold: decrease by 0.1 |
| Clearance | the module PCB does not fit the recess: increase; it is loose: decrease (at least 0.1) |
| StrapSlot, StrapWidth | the strap does not pass through: increase |
| StrapDepth | the strap sticks out below the board: increase |
| BatteryChamfer, EdgeChamfer, BedRound, StrapRound | size of chamfers and roundings, 0 = none |

Change the other parameters (thicknesses, gaps, channels) only rarely. After a change always run the checks below.

## PREVIEW

The list sets only the **sample fitting** (component `Sample_fitting`, not printed). It has no effect on the board shape, since all slots are the same.

```
PREVIEW = ["J2", "TX", "TX", "J2",
           "J2", "RCK", "RCK", "J2",
           "BTN", "BTN", "BTN", "BTN"]
```

- Order: from the **bottom row** (at the batteries), within a row **left to right**. The split into lines is only for readability.
- Module codes:

| Code | Module |
|---|---|
| J2 | dual-axis joystick XA011 |
| J1 | single-axis joystick XA009 |
| BTN | button XA008 |
| RCK | three-position rocker XA010 |
| TX | transmitter XA003 + XA005 |
| None | the slot stays empty in the sample |

- The number of items should match `SlotColumns x SlotRows`. Slots without an item stay empty, extra items are not used.
- Transmitters (TX) belong in the bottom row close to the switches, so the power cable is short.

## After a change

Run in this order (from the project root):

```powershell
python scripts/preview_layout.py
```

```powershell
python scripts/check_thin_top.py
```

1. `preview_layout.py` draws the assemblies to `previews/layout_remote.png`. For your own assembly add a line to `CONFIGS` in that script, e.g. `("My assembly", {"SlotColumns": 3, "BatteryRight": 0}),`.
2. `check_thin_top.py` must report 0 thin spots.
3. Then Fusion (run the script, Generate in the window), export the STL and check:

```powershell
python scripts/check_stl.py
```
