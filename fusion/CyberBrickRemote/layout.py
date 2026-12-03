"""Layout of the CyberBrick remote board - pure Python (no Fusion API), shared by the Fusion
script CyberBrickRemote.py and by the scripts in scripts/. The geometry shared with the other
products (beds, cavities, channels, raised blocks, battery strap) is in fusion/common/cb_geometry.py;
its names are available here too (L.bed_path, L.passages, ...).

Board frame (mm): X = right, Y = away from the user (top edge of the remote), Z = up,
bottom of the board Z = 0.

The board is a grid of identical "slots". A slot takes any control or the transmitter:
dual / single axis joystick XA011 / XA009, button XA008, three-position rocker XA010,
transmitter XA003 + XA005. Each module sits at its own offset in the slot so that its mounting
holes hit the common hole set (fusion/common/modules/pozice.json, made by scripts/prepare_slot.py).
A slot is a PCB recess with one cavity under it; the material left around it are the blocks with
the screw holes. Cable channels fill the whole gaps between the slots and run above and below the
grid; the cavities open into them. The power switch XA007 and the batteries have their own beds in
one row below the grid: one battery group in the middle, or two (BatteryLeft, BatteryRight) at the
sides, the right one mirrored. A 14500 gets SwitchCount switches next to it, the 3x AAA box none
(its switch is built in).

What to edit here (see LAYOUT_EDITING_CS.md): PARAMS (defaults of a new design) and PREVIEW (which
module the sample fitting puts in which slot).
"""

from cb_geometry import *                     # noqa: F401,F403  (L.bed_path, L.passages, ...)
from cb_geometry import (BATTERY_CODES, bed_size, bottom_channel, defaults_of, dialog_groups_of, item_rect,
                         outline, slot_rect_local, strap_on, top_channel)

PARAMS = {        # name: (default, unit, comment)
    "SlotColumns": (4, "", "Pocet sloupcu pozic"),
    "SlotRows": (3, "", "Pocet rad pozic"),
    "SwitchCount": (1, "", "Pocet vypinacu XA007 vedle kazde baterie 14500 (box AAA ma vypinac vestaveny)"),
    "BatteryLeft": (1, "", "Baterie vlevo: 0 = zadna, 1 = 14500 7,4 V PC003 (s vypinacem XA007), 2 = box 3x AAA XA012 (vypinac vestaveny); je-li vyplnena jen jedna strana, baterie je uprostred"),
    "BatteryRight": (2, "", "Baterie vpravo (zrcadlove): 0 = zadna, 1 = 14500 7,4 V PC003 (s vypinacem XA007), 2 = box 3x AAA XA012 (vypinac vestaveny)"),
    "BoardThickness": (10.0, "mm", "Tloustka desky"),
    "FloorThickness": (1.2, "mm", "Nejmensi tloustka dna pod dutinami a baterii"),
    "PcbRecess": (1.6, "mm", "Hloubka luzka pro desku plosneho spoje (1,6 = zarovnano s povrchem)"),
    "Clearance": (0.3, "mm", "Vule kolem desek plosnych spoju a baterie"),
    "BedRound": (3.0, "mm", "Zaobleni vnejsich rohu luzek pozic a vypinacu; kde je roh desky plosneho spoje blizko, zmensi se samo (0 = ostre)"),
    "PowerRowGap": (20.0, "mm", "Mezera mezi luzky baterii a vypinacu a spodni radou pozic: sachta na napajeci kabely a konektory pres celou sirku mrizky (stena k luzkum zustava)"),
    "CableGap": (4.5, "mm", "Mezera pod deskami modulu v pozicich pro kabel vedeny horem: bloky s dirami jsou zvysene az k desce modulu, kabel vede pod modulem podelne dutinou (0 = desky v luzku jako drive)"),
    "Ledge": (1.2, "mm", "Okraj lozka, na kterem lezi deska plosneho spoje nad dutinou"),
    "BossDiameter": (6.0, "mm", "Prumer sloupku pod montazni dirou (v pozici se zmensi, kde by zasahl do vyvodu)"),
    "ScrewHoleDiameter": (2.2, "mm", "Prumer diry pro sroub M2,5 (rezani zavitu do plastu)"),
    "ScrewHoleDepth": (6.0, "mm", "Hloubka diry pro sroub"),
    "CavityMargin": (0.6, "mm", "Rezerva pod vyvody v dutine"),
    "ModuleGap": (7.0, "mm", "Mezera mezi pozicemi a luzky (vede v ni kanal pro kabely)"),
    "Passages": (1, "", "1 = kanaly pro kabely pres cele mezery mezi pozicemi, dutiny do nich otevrene"),
    "ChannelWidth": (4.0, "mm", "Kanal pod mrizkou: stena k luzkum baterie a vypinace je (ModuleGap - ChannelWidth) / 2"),
    "EdgeMargin": (5.0, "mm", "Okraj desky kolem pozic a luzek"),
    "RectOutline": (1, "", "Obrys desky: 1 = obdelnik, 0 = obalka prvku se zkosenymi rohy"),
    "EdgeChamfer": (1.0, "mm", "Zkoseni horni a spodni obvodove hrany desky (0 = bez zkoseni)"),
    "ShowModules": (1, "", "Ukazka osazeni: 0 = jen deska, 1 = zjednodusene meshe (rychle), 2 = telesa ze STEP (presne, na kontrolu kolizi)"),
    "Strap": (1, "", "1 = pasek se suchym zipem pres baterii: dva otvory vedle luzka a drazka zespodu"),
    "StrapWidth": (14.0, "mm", "Sirka pasku se suchym zipem (otvor je o 1 mm delsi)"),
    "StrapSlot": (2.0, "mm", "Sirka otvoru pro pasek"),
    "StrapDepth": (1.5, "mm", "Hloubka drazky pro pasek na spodku desky (o tolik vys lezi baterie)"),
    "BatteryChamfer": (1.0, "mm", "Zkoseni horni hrany luzka baterie a otvoru pro pasek (0 = bez)"),
    "StrapRound": (0.8, "mm", "Zaobleni hrany, pres kterou se pasek ohyba do drazky (0 = bez)"),
    "TestPiece": (1, "", "Zkusebni dily vedle desky: 0 = zadne, 1 = samostatny dil na kazdou soucast pouzitou na desce, 2 = vsechny dily (pozice, vypinac, baterie 14500, box AAA) i kdyz nejsou na desce"),
}


def battery_codes(p):
    """[left, right] battery codes from BatteryLeft and BatteryRight (None = no battery there);
    a single battery (one side 0) is placed in the middle."""
    return [BATTERY_CODES.get(int(round(p[k]))) for k in ("BatteryLeft", "BatteryRight")]
SLOT_MODULES = ["J2", "J1", "BTN", "RCK", "TX"]
# sample fitting for the preview: slots numbered bottom row first, left to right
# transmitters in the bottom row, next to the power switch (short power cable)
PREVIEW = ["J2", "TX", "TX", "J2",
           "J2", "RCK", "RCK", "J2",
           "BTN", "BTN", "BTN", "BTN"]


# settings window shown when the script starts (CyberBrickRemote.py): label of each parameter,
# texts of the drop-down lists (value = position in the list) and the groups; every parameter
# not named in DIALOG_GROUPS goes to the last, collapsed group
DIALOG_LABELS = {
    "SlotColumns": "Sloupce pozic", "SlotRows": "Řady pozic",
    "BatteryLeft": "Baterie vlevo", "BatteryRight": "Baterie vpravo",
    "SwitchCount": "Vypínače u baterie 14500", "ShowModules": "Ukázka osazení",
    "TestPiece": "Zkušební díly", "ScrewHoleDiameter": "Díra pro šroub M2,5",
    "ScrewHoleDepth": "Hloubka díry pro šroub", "Clearance": "Vůle kolem desek",
    "StrapWidth": "Šířka pásku", "StrapSlot": "Šířka otvoru pro pásek",
    "StrapDepth": "Hloubka drážky pro pásek", "Strap": "Pásek přes baterii",
    "BatteryChamfer": "Zkosení lůžka baterie", "StrapRound": "Zaoblení hrany pro pásek",
    "EdgeChamfer": "Zkosení obvodu desky", "BedRound": "Zaoblení rohů lůžek",
    "BoardThickness": "Tloušťka desky", "FloorThickness": "Nejmenší tloušťka dna",
    "PcbRecess": "Hloubka lůžka desky modulu", "Ledge": "Okraj pod deskou modulu",
    "BossDiameter": "Průměr sloupku pod dírou", "CableGap": "Mezera pro kabel pod moduly",
    "PowerRowGap": "Mezera nad bateriemi a vypínači", "CavityMargin": "Rezerva pod vývody",
    "ModuleGap": "Mezera mezi pozicemi", "Passages": "Kanály pro kabely",
    "ChannelWidth": "Šířka kanálu pod mřížkou", "EdgeMargin": "Okraj desky",
    "RectOutline": "Obdélníkový obrys desky",
}
BATTERY_CHOICES = ["žádná", "14500 7,4 V (s vypínačem)", "box 3x AAA (vypínač vestavěný)"]
DIALOG_CHOICES = {
    "BatteryLeft": BATTERY_CHOICES,
    "BatteryRight": BATTERY_CHOICES,
    "ShowModules": ["ne, jen deska", "zjednodušené meshe (rychlé)", "tělesa ze STEP (přesné)"],
    "TestPiece": ["žádné", "díly použité na desce", "všechny díly (i box AAA, 14500, vypínač)"],
}
# English texts of the settings window (used when Fusion runs in another language than Czech)
DIALOG_LABELS_EN = {
    "SlotColumns": "Slot columns", "SlotRows": "Slot rows",
    "BatteryLeft": "Battery left", "BatteryRight": "Battery right",
    "SwitchCount": "Switches with a 14500 battery", "ShowModules": "Sample fitting",
    "TestPiece": "Test pieces", "ScrewHoleDiameter": "Hole for M2.5 screw",
    "ScrewHoleDepth": "Screw hole depth", "Clearance": "Clearance around PCBs",
    "StrapWidth": "Strap width", "StrapSlot": "Strap slot width",
    "StrapDepth": "Strap groove depth", "Strap": "Strap over the battery",
    "BatteryChamfer": "Battery bed chamfer", "StrapRound": "Strap edge rounding",
    "EdgeChamfer": "Board edge chamfer", "BedRound": "Bed corner rounding",
    "BoardThickness": "Board thickness", "FloorThickness": "Minimum floor thickness",
    "PcbRecess": "Module PCB recess depth", "Ledge": "Ledge under the module PCB",
    "BossDiameter": "Boss diameter under a hole", "CableGap": "Cable gap under the modules",
    "PowerRowGap": "Gap above batteries and switches", "CavityMargin": "Margin below the pins",
    "ModuleGap": "Gap between slots", "Passages": "Cable channels",
    "ChannelWidth": "Channel width under the grid", "EdgeMargin": "Board margin",
    "RectOutline": "Rectangular board outline",
}
BATTERY_CHOICES_EN = ["none", "14500 7.4 V (with switch)", "3x AAA box (built-in switch)"]
DIALOG_CHOICES_EN = {
    "BatteryLeft": BATTERY_CHOICES_EN,
    "BatteryRight": BATTERY_CHOICES_EN,
    "ShowModules": ["no, board only", "simplified meshes (fast)", "STEP bodies (exact)"],
    "TestPiece": ["none", "parts used on the board", "all parts (also AAA box, 14500, switch)"],
}
DIALOG_GROUPS_EN = {"Sestava": "Assembly", "Výroba (podle zkušebního tisku)": "Manufacturing (from the test print)",
                    "Rozměry a tvar (měnit jen výjimečně)": "Dimensions and shape (change only rarely)"}
DIALOG_CHECKS = ["Strap", "Passages", "RectOutline"]       # 0 / 1
DIALOG_LIMITS = {"SlotColumns": (0, 10), "SlotRows": (0, 10), "SwitchCount": (0, 3)}
DIALOG_GROUPS = [
    ("Sestava", True, ["SlotColumns", "SlotRows", "BatteryLeft", "BatteryRight", "SwitchCount",
                       "PowerRowGap", "CableGap", "ShowModules", "TestPiece"]),
    ("Výroba (podle zkušebního tisku)", False, ["ScrewHoleDiameter", "Clearance", "StrapWidth", "StrapSlot",
                                                "StrapDepth", "BatteryChamfer", "EdgeChamfer", "BedRound",
                                                "StrapRound"]),
    ("Rozměry a tvar (měnit jen výjimečně)", False, []),
]


def dialog_groups():
    """[(title, expanded, [parameter names])], the last group gets every parameter not listed."""
    return dialog_groups_of(DIALOG_GROUPS, PARAMS)


def defaults():
    return defaults_of(PARAMS)


TEST_NAMES = {"SLOT": "Pozice", "SW": "Vypinac", "BAT": "Baterie_14500", "AAA": "Box_AAA"}


def test_pieces(mods, slot, p):
    """Parts for the separate test pieces, each once, in the order slot, switch, 14500, AAA box:
    TestPiece 1 = the parts used on the board, 2 = all of them."""
    mode = int(round(p.get("TestPiece", 0)))
    if mode < 1:
        return []
    if mode >= 2:
        return list(TEST_NAMES)
    used = {q["code"] for q in layout(mods, slot, p)[0]}
    return [c for c in TEST_NAMES if c in used]


def layout(mods, slot, p, test=None):
    """Return placements [{code, x, y}] and the board outline.
    code 'SLOT' = slot origin (x, y); other codes = centre of the module bed."""
    gap = p["ModuleGap"]
    cols = max(0, int(round(p["SlotColumns"])))
    rows = max(0, int(round(p["SlotRows"])))
    n_sw = max(0, int(round(p["SwitchCount"])))
    bats = battery_codes(p)
    if test:        # separate test piece of one part: "SLOT", "SW", "BAT" or "AAA"
        cols = rows = 1 if test == "SLOT" else 0
        n_sw = 1 if test == "SW" else 0
        bats = [test if test in BATTERY_CODES.values() else None, None]
    sx0, sy0, sx1, sy1 = slot_rect_local(slot, p)
    sw_, sh_ = sx1 - sx0, sy1 - sy0

    placed = []
    y = 0.0
    # bottom row: each battery with its power switches next to it (the 3x AAA box has its own
    # switch); with two batteries one group at each side of the grid, the right one mirrored
    # (switches towards the middle, turned by 180 degrees)
    def group(bat, n):
        g = [(bat,) + bed_size(mods[bat], p)] if bat else []
        return g + [("SW",) + bed_size(mods["SW"], p)] * n

    present = [b for b in bats if b]
    groups = [group(b, n_sw if b == "BAT" else 0) for b in present] or [group(None, n_sw)]
    groups = [g for g in groups if g]
    if groups:
        grid_w = cols * sw_ + (cols - 1) * gap if rows and cols else 0.0
        widths = [sum(w for _, w, _ in g) + (len(g) - 1) * gap for g in groups]
        row_h = max(h for g in groups for _, _, h in g)
        if len(groups) == 2:
            span = max(grid_w, sum(widths) + gap)
            x0s = [-span / 2, span / 2 - widths[1]]
            # a group of a battery alone (3x AAA box, no switch) is centred in the free space
            # between the other group and its edge of the board
            for i in (0, 1):
                if len(groups[i]) == 1 and len(groups[1 - i]) > 1:
                    lo, hi = ((-span / 2, x0s[1] - gap) if i == 0 else (x0s[0] + widths[0] + gap, span / 2))
                    x0s[i] = (lo + hi - widths[i]) / 2
            starts = [(x0s[0], groups[0], False), (x0s[1], groups[1][::-1], True)]
        else:
            starts = [(-widths[0] / 2, groups[0], False)]
        for x, items, flip in starts:
            for code, w, h in items:
                q = {"code": code, "x": x + w / 2, "y": row_h / 2}
                turn = flip
                if code in BATTERY_CODES.values():
                    # the battery lead points towards the middle of the board (to its switch);
                    # a single battery keeps its lead to the right (+x), where its switches are
                    wire = mods[code].get("wire_side", "+x")
                    turn = (wire == "+x") == flip
                if turn:            # turned by 180 degrees about the vertical axis
                    q["flip"] = True
                placed.append(q)
                x += w + gap
        y = row_h + max(gap, p.get("PowerRowGap", gap))
        if strap_on(p) and present and rows and cols:
            # the strap slot above each battery must keep a wall of (gap - ChannelWidth) / 2 plus
            # the chamfer to the channel below the grid
            slot_top = row_h / 2 + max(bed_size(mods[b], p)[1] for b in present) / 2 + p["StrapSlot"]
            wall = (gap - p["ChannelWidth"]) / 2 + p.get("BatteryChamfer", 0.0)
            y = max(y, slot_top + wall + gap / 2 + p["ChannelWidth"] / 2)
    if rows and cols:
        grid_w = cols * sw_ + (cols - 1) * gap
        for r in range(rows):
            for c in range(cols):
                # slot origin so that its bed is at the grid cell
                cx = -grid_w / 2 + c * (sw_ + gap) - sx0
                cy = y + r * (sh_ + gap) - sy0
                placed.append({"code": "SLOT", "x": cx, "y": cy, "index": r * cols + c})
    if not placed:
        raise ValueError("Neni co rozmistit - vsechny pocty jsou 0.")
    rects = [item_rect(q, mods, slot, p) for q in placed]
    extra = [r for r in (top_channel(placed, mods, slot, p), bottom_channel(placed, mods, slot, p)) if r]
    rects += extra
    dx = -(min(r[0] for r in rects) + max(r[2] for r in rects)) / 2
    dy = -(min(r[1] for r in rects) + max(r[3] for r in rects)) / 2
    for q in placed:
        q["x"] += dx
        q["y"] += dy
    extra = [r for r in (top_channel(placed, mods, slot, p), bottom_channel(placed, mods, slot, p)) if r]
    return placed, outline(placed, mods, slot, p, extra)
