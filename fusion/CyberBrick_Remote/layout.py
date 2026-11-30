"""Layout of the CyberBrick remote board - pure Python (no Fusion API), shared by the Fusion
script CyberBrick_Remote.py and by scripts/preview_layout.py.

Board frame (mm): X = right, Y = away from the user (top edge of the remote), Z = up,
bottom of the board Z = 0.

The board is a grid of identical "slots". A slot takes any control or the transmitter:
dual / single axis joystick XA011 / XA009, button XA008, three-position rocker XA010,
transmitter XA003 + XA005. Each module sits at its own offset in the slot so that its mounting
holes hit the common hole set (moduly/pozice.json, made by scripts/prepare_slot.py).
A slot is a PCB recess with one cavity under it; the material left around it are the blocks with
the screw holes. Cable channels fill the whole gaps between the slots and run above and below the
grid; the cavities open into them. The power switch XA007 and the batteries have their own beds in
one row below the grid: one battery group in the middle, or two (BatteryLeft, BatteryRight) at the
sides, the right one mirrored. A 14500 gets SwitchCount switches next to it, the 3x AAA box none
(its switch is built in).

What to edit here (see LAYOUT_EDITING_CZ.md): PARAMS (defaults of a new design) and PREVIEW (which
module the sample fitting puts in which slot).
"""
import math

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

BATTERY_CODES = {1: "BAT", 2: "AAA"}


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


# settings window shown when the script starts (CyberBrick_Remote.py): label of each parameter,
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
    named = {k for _, _, ks in DIALOG_GROUPS for k in ks}
    rest = [k for k in PARAMS if k not in named]
    return [(t, e, ks or rest) for t, e, ks in DIALOG_GROUPS]


def defaults():
    return {k: v[0] for k, v in PARAMS.items()}


def bed_size(mod, p):
    c = p["Clearance"]
    return mod["w"] + 2 * c, mod["h"] + 2 * c


def slot_rect_local(slot, p):
    """Slot bed (PCB envelope + clearance) relative to the slot origin."""
    c = p["Clearance"]
    x0, y0, x1, y1 = slot["env"]
    return (x0 - c, y0 - c, x1 + c, y1 + c)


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


def item_rect(q, mods, slot, p):
    if q["code"] == "SLOT":
        x0, y0, x1, y1 = slot_rect_local(slot, p)
        return (q["x"] + x0, q["y"] + y0, q["x"] + x1, q["y"] + y1)
    return bed_rect(q, mods, p)


def bed_rect(q, mods, p):
    w, h = bed_size(mods[q["code"]], p)
    return (q["x"] - w / 2, q["y"] - h / 2, q["x"] + w / 2, q["y"] + h / 2)


def outline(placed, mods, slot, p, extra=(), seg=6):
    """Board outline grown by EdgeMargin with rounded corners: the bounding rectangle of all
    beds and slots (RectOutline = 1) or their convex hull."""
    r = p["EdgeMargin"]
    rects = [item_rect(q, mods, slot, p) for q in placed] + list(extra)
    if int(round(p.get("RectOutline", 0))) == 1:
        rects = [(min(a[0] for a in rects), min(a[1] for a in rects),
                  max(a[2] for a in rects), max(a[3] for a in rects))]
    pts = []
    for xa, ya, xb, yb in rects:
        for cx, cy, a0 in ((xb, yb, 0), (xa, yb, 90), (xa, ya, 180), (xb, ya, 270)):
            for i in range(seg + 1):
                a = math.radians(a0 + 90.0 * i / seg)
                pts.append((round(cx + r * math.cos(a), 4), round(cy + r * math.sin(a), 4)))
    return convex_hull(pts)


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for pt in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], pt) <= 1e-9:
            lower.pop()
        lower.append(pt)
    for pt in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], pt) <= 1e-9:
            upper.pop()
        upper.append(pt)
    return lower[:-1] + upper[:-1]          # counter-clockwise


# passage windows relative to the slot origin, clear of the bosses (see moduly/pozice.json)
def slot_cavity_key(q, placed, p):
    """Which cavity variant a slot gets: "<top open><bottom open>"; a side is open when a channel
    runs next to it (a slot above / below, the channel above the grid, the channel below the grid
    towards the bed row)."""
    if int(round(p.get("Passages", 0))) != 1:
        return "00"
    slots = [s for s in placed if s["code"] == "SLOT"]
    col = [s["y"] for s in slots if abs(s["x"] - q["x"]) < 1e-6]
    beds = bottom_open(placed, p)
    top = True                       # a slot above or the channel above the grid
    bot = any(y < q["y"] - 1e-6 for y in col) or (beds and abs(q["y"] - min(s["y"] for s in slots)) < 1e-6)
    return f"{int(top)}{int(bot)}"


def cavity_x(slot):
    """x extent of the cavity where it opens into a channel (relative to the slot origin)."""
    xs = [x for x, _ in path_outline(slot["cavity_paths"]["11"])]
    return min(xs), max(xs)


def passages(placed, mods, slot, p):
    """Cable channels as rectangles (x0, y0, x1, y1), cut from the top surface down to the slot
    cavity floor. They fill the whole gaps between the slots (no thin walls); the slot cavities open
    into them (slot_cavity_key). Below the grid one channel runs along the bottom row, as wide as
    its cavities reach, with a wall towards the battery and switch beds (their cables run on top)."""
    if int(round(p.get("Passages", 0))) != 1:
        return []
    return channel_net(placed, mods, slot, p)


def cavity_path_sharp(slot, key, p):
    """Cavity variant `key` with sharp corners where it opens into a channel (the 1.5 mm arcs at the
    bed edge become two lines): used for the raised blocks, whose corners are then all rounded
    with one radius."""
    y0, y1 = slot_rect_local(slot, p)[1::2]
    out = []
    for seg in slot["cavity_paths"][key]:
        if seg[0] == "arc":
            a, b = seg[1], seg[3]
            on = [abs(pt[1] - y) < 1e-6 for pt in (a, b) for y in (y0, y1)]
            if any(on[:2]) != any(on[2:]):          # exactly one end on the bed edge
                edge, other = (a, b) if any(on[:2]) else (b, a)
                corner = [other[0], edge[1]]
                out += [("line", a, corner), ("line", corner, b)]
                continue
        out.append(seg)
    return out


def bottom_open(placed, p):
    """A channel runs below the grid: towards the bed row, or always with the raised blocks
    (CableGap), so a cable can pass below the modules lengthwise through the cavities."""
    return any(q["code"] != "SLOT" for q in placed) or post_height(p) > 0


def bottom_channel(placed, mods, slot, p):
    """Channel below the grid when there is no bed row to make room for it (raised blocks on a
    board without batteries and switches, or the slot test piece); else None."""
    if int(round(p.get("Passages", 0))) != 1 or not slot.get("cavity_paths"):
        return None
    if any(q["code"] != "SLOT" for q in placed) or post_height(p) <= 0:
        return None
    slots = [q for q in placed if q["code"] == "SLOT"]
    if not slots:
        return None
    cw, gap = p["ChannelWidth"] / 2, p["ModuleGap"]
    rs = [item_rect(q, mods, slot, p) for q in slots]
    gy0 = min(r[1] for r in rs)
    return (min(r[0] for r in rs), gy0 - gap / 2 - cw, max(r[2] for r in rs), gy0)


def top_channel(placed, mods, slot, p):
    """Channel above the top row (over the whole grid width, like the one below it), so the
    top row cavities open upwards too and the column channels have somewhere to go."""
    if int(round(p.get("Passages", 0))) != 1 or not slot.get("cavity_paths"):
        return None
    slots = [q for q in placed if q["code"] == "SLOT"]
    if not slots:
        return None
    cw, gap = p["ChannelWidth"] / 2, p["ModuleGap"]
    rs = [item_rect(q, mods, slot, p) for q in slots]
    gy1 = max(r[3] for r in rs)
    return (min(r[0] for r in rs), gy1, max(r[2] for r in rs), gy1 + gap / 2 + cw)


def channel_net(placed, mods, slot, p):
    """Whole gaps between the rows of slots, gaps between the columns from the lowest to the highest
    row channel (nothing leads off the board) and the channel below the grid."""
    slots = [q for q in placed if q["code"] == "SLOT"]
    if not slots:
        return []
    rs = [item_rect(q, mods, slot, p) for q in slots]
    cw, gap = p["ChannelWidth"] / 2, p["ModuleGap"]
    gx0, gy0 = min(r[0] for r in rs), min(r[1] for r in rs)
    gx1 = max(r[2] for r in rs)
    xs = sorted({round(r[0], 3) for r in rs})[1:]          # left edges of the 2nd, 3rd ... column
    ys = sorted({round(r[1], 3) for r in rs})[1:]          # bottom edges of the 2nd, 3rd ... row
    rows = [(gx0, y - gap, gx1, y) for y in ys]
    if bottom_open(placed, p):
        # cable shaft below the grid: it fills the gap down to a wall of (gap - ChannelWidth) / 2
        # above the switch and battery beds (above a strap slot plus its chamfer)
        y0 = gy0 - gap / 2 - cw
        lim = None
        for q in placed:
            if q["code"] == "SLOT":
                continue
            top = item_rect(q, mods, slot, p)[3]
            wall = (gap - p["ChannelWidth"]) / 2
            if q["code"] in BATTERY_CODES.values() and strap_on(p):
                top += p["StrapSlot"]
                wall += p.get("BatteryChamfer", 0.0)
            lim = top + wall if lim is None else max(lim, top + wall)
        if lim is not None:
            y0 = min(y0, lim)
        rows.append((gx0, y0, gx1, gy0))
    top = top_channel(placed, mods, slot, p)
    if top:
        rows.append(top)
    out = list(rows)
    if len(rows) > 1:
        lo, hi = min(r[1] for r in rows), max(r[3] for r in rows)
        out += [(x - gap, lo, x, hi) for x in xs]
    return out


def disjoint_groups(rects, gap=0.05):
    """Split rectangles into groups whose members do not touch or overlap (greedy)."""
    def touch(a, b):
        return a[0] <= b[2] + gap and b[0] <= a[2] + gap and a[1] <= b[3] + gap and b[1] <= a[3] + gap
    groups = []
    for r in rects:
        for g in groups:
            if not any(touch(r, o) for o in g):
                g.append(r)
                break
        else:
            groups.append([r])
    return groups


def path_outline(segs, n=16):
    """Sampled outline of a fillet path (for checks and previews)."""
    out = []
    for kind, *q in segs:
        if kind == "line":
            out.append(tuple(q[0]))
        else:
            (ax, ay), (mx, my), (bx, by) = q
            # circle through three points
            d = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
            ux = ((ax * ax + ay * ay) * (my - by) + (mx * mx + my * my) * (by - ay) + (bx * bx + by * by) * (ay - my)) / d
            uy = ((ax * ax + ay * ay) * (bx - mx) + (mx * mx + my * my) * (ax - bx) + (bx * bx + by * by) * (mx - ax)) / d
            rr = math.hypot(ax - ux, ay - uy)
            a0, am, a1 = (math.atan2(y - uy, x - ux) for x, y in ((ax, ay), (mx, my), (bx, by)))
            # go from a0 to a1 through am
            def norm(a):
                return (a - a0) % (2 * math.pi)
            sweep = norm(a1) if norm(am) < norm(a1) else norm(a1) - 2 * math.pi
            out += [(ux + rr * math.cos(a0 + sweep * k / n), uy + rr * math.sin(a0 + sweep * k / n)) for k in range(n)]
    return out


def cavity_depth(below, p):
    """Cavity depth under a PCB (from the PCB bottom) and whether it is shorter than needed."""
    room = p["BoardThickness"] - p["PcbRecess"] - p["FloorThickness"]
    need = below + p["CavityMargin"]
    return min(need, room), need > room


def post_height(p):
    """Height of the raised blocks under the slot PCBs above the recess floor: the PCB bottom ends
    CableGap above the top surface; the cavity stays open along the slot, a cable runs below the
    module through it (0 = PCB in the recess as before)."""
    g = p.get("CableGap", 0.0)
    return p["PcbRecess"] + g if g > 0 else 0.0


def pcb_seat(p):
    """Height of the bottom of a slot PCB (recess floor, or the top of the raised blocks)."""
    return p["BoardThickness"] - p["PcbRecess"] + post_height(p)


def strap_on(p):
    return int(round(p.get("Strap", 0))) == 1


def battery_floor(p):
    """Height of the battery bed floor: the strap groove below it needs material above."""
    return p["FloorThickness"] + (p["StrapDepth"] if strap_on(p) else 0.0)


def battery_depth(p):
    return p["BoardThickness"] - battery_floor(p)


def bed_radii(fit, p):
    """Corner radii of a bed (BL, BR, TR, TL): min(BedRound, fit), below 0.1 mm sharp."""
    br = p.get("BedRound", 0.0)
    rs = [max(0.0, min(br, f)) for f in fit]
    return [r if r >= 0.1 else 0.0 for r in rs]


def item_radii(q, slot, p):
    fit = {"SLOT": slot.get("bed_fit"), "SW": slot.get("switch_bed_fit")}.get(q["code"])
    if fit and q.get("flip"):            # turned by 180 degrees (mirrored left-right, it is symmetric in y)
        fit = [fit[1], fit[0], fit[3], fit[2]]
    return bed_radii(fit, p) if fit else [p.get("BedRound", 0.0)] * 4


def flip_path(segs, flip):
    """Path mirrored left-right (x -> -x) for a switch turned by 180 degrees."""
    if not flip:
        return segs
    return [[k] + [[-x, y] for x, y in pts] for k, *pts in segs]


def _cut_tests(placed, mods, slot, p):
    """Point tests for the cable cuts: inside a channel, inside a slot bed (pocket)."""
    rects = passages(placed, mods, slot, p)
    beds = [item_rect(q, mods, slot, p) for q in placed]

    def inside(rs, x, y):
        return any(r[0] < x < r[2] and r[1] < y < r[3] for r in rs)
    return rects, (lambda x, y: inside(rects, x, y)), (lambda x, y: inside(beds, x, y))


def point_in_path(path, x, y):
    """Point inside a closed path of lines and arcs (ray casting on its outline)."""
    pts = path_outline(path)
    inside = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def open_test(placed, mods, slot, p):
    """Test whether a point (x, y) below the top surface is empty space next to a raised block:
    inside a cable channel or inside a slot cavity."""
    _, in_cut, _ = _cut_tests(placed, mods, slot, p)
    cavs = [(q["x"], q["y"], cavity_path_sharp(slot, slot_cavity_key(q, placed, p), p))
            for q in placed if q["code"] == "SLOT"]

    def test(x, y):
        return in_cut(x, y) or any(point_in_path(c, x - qx, y - qy) for qx, qy, c in cavs)
    return test


def pocket_radii(q, placed, mods, slot, p):
    """Corner radii of the bed pocket as cut: a corner lying on the edge of a channel stays sharp
    (a rounded one would leave a thin blade between its arc and the channel edge); where it is an
    outer corner of the material, channel_corners rounds it over the full depth."""
    rs = item_radii(q, slot, p)
    chans = passages(placed, mods, slot, p)
    x0, y0, x1, y1 = item_rect(q, mods, slot, p)
    tol = 1e-3
    out = []
    for (cx, cy), r in zip(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), rs):
        on = any(c[0] - tol <= cx <= c[2] + tol and c[1] - tol <= cy <= c[3] + tol for c in chans)
        out.append(0.0 if on else r)
    return out


def channel_corners(placed, mods, slot, p):
    """Rounded outer corners of the material between the channels and passages: at every inner
    corner of the cable cuts (channels crossing or meeting, a passage crossing a channel) a small
    piece (corner square minus the quarter circle) is cut away. Next to a bed corner the radius
    equals that bed corner (BedRound), elsewhere (a passage crossing a channel) it is limited by the
    wall to the bed. Channel ends at the board margin make no corner. Returns paths for Sk.path."""
    br = p.get("BedRound", 0.0)
    if int(round(p.get("Passages", 0))) != 1 or br <= 0:
        return []
    rects, in_cut, _ = _cut_tests(placed, mods, slot, p)
    eps = 0.003
    xs = sorted({round(v, 4) for r in rects for v in (r[0], r[2])})
    ys = sorted({round(v, 4) for r in rects for v in (r[1], r[3])})
    items = [(q, item_rect(q, mods, slot, p)) for q in placed]
    out = []
    for cx in xs:
        for cy in ys:
            pts = {(sx, sy): (cx + sx * eps, cy + sy * eps) for sx in (1, -1) for sy in (1, -1)}
            quads = [k for k, (x, y) in pts.items() if not in_cut(x, y)]
            if len(quads) != 1:
                continue
            sx, sy = quads[0]                      # the material lies in this quadrant
            idx = {(1, 1): 0, (-1, 1): 1, (-1, -1): 2, (1, -1): 3}[(sx, sy)]
            R, wall = None, br
            for q, r in items:
                bx = r[0] if sx == 1 else r[2]
                by = r[1] if sy == 1 else r[3]
                dx, dy = (bx - cx) * sx, (by - cy) * sy
                if dx >= -1e-6 and dy >= -1e-6 and math.hypot(dx, dy) <= p["ModuleGap"]:
                    R = item_radii(q, slot, p)[idx]   # bed corner right next to it: same radius
                    break
                # bed straight ahead in the material quadrant: the wall limits the radius
                if r[1] - 1e-6 <= cy + sy * 0.5 <= r[3] + 1e-6 and dx >= -1e-6:
                    wall = min(wall, dx)
                if r[0] - 1e-6 <= cx + sx * 0.5 <= r[2] + 1e-6 and dy >= -1e-6:
                    wall = min(wall, dy)
            if R is None:
                R = wall
            if R < 0.1:
                continue
            a, b = (cx + sx * R, cy), (cx, cy + sy * R)
            k = R * (1 - 0.7071067811865476)
            out.append([("line", (cx, cy), a), ("arc", a, (cx + sx * k, cy + sy * k), b), ("line", b, (cx, cy))])
    return out


def _channel_corner_radii(rect, placed, mods, slot, p):
    """Radius of each corner of a channel (BL, BR, TR, TL): a corner with nothing cut outside it
    (a channel end, at full depth the beds are solid) gets min(BedRound, half the channel size)."""
    br = p.get("BedRound", 0.0)
    rects, in_cut, _ = _cut_tests(placed, mods, slot, p)
    x0, y0, x1, y1 = rect
    rmax = min(br, (x1 - x0) / 2, (y1 - y0) / 2)
    eps = 0.003
    radii = []
    for cx, cy, sx, sy in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)):
        around = [(cx + sx * eps, cy + sy * eps), (cx + sx * eps, cy - sy * eps), (cx - sx * eps, cy + sy * eps)]
        free = not any(in_cut(x, y) for x, y in around)
        radii.append(rmax if free and rmax >= 0.1 else 0.0)
    return radii


def channel_end_fills(placed, mods, slot, p):
    """With the raised blocks (CableGap): the material left in the rounded corners of the channel
    ends that lie at a block corner (square minus quarter circle). It is raised up to the module
    PCB like the blocks, so the S of the channel end rounding and the block rounding runs up to
    the block top. Returns paths for Sk.path."""
    if post_height(p) <= 0:
        return []
    bed_corners = [(x, y) for q in placed if q["code"] == "SLOT"
                   for r in [item_rect(q, mods, slot, p)] for x in (r[0], r[2]) for y in (r[1], r[3])]
    out = []
    for rect in passages(placed, mods, slot, p):
        x0, y0, x1, y1 = rect
        rs = _channel_corner_radii(rect, placed, mods, slot, p)
        for (cx, cy, sx, sy), r in zip(((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)), rs):
            if r < 0.1 or not any(abs(cx - bx) < 0.01 and abs(cy - by) < 0.01 for bx, by in bed_corners):
                continue
            ux, uy = cx - sx * r, cy - sy * r          # centre of the channel corner arc
            k = r / math.sqrt(2)
            a, b = (ux, cy), (cx, uy)                    # arc ends on the two channel edges
            out.append([("line", a, (cx, cy)), ("line", (cx, cy), b),
                        ("arc", b, (ux + sx * k, uy + sy * k), a)])
    return out


def cut_path(rect, placed, mods, slot, p):
    """Channel rectangle as a path (cut over the full depth) with its free corners rounded."""
    return bed_path(rect, _channel_corner_radii(rect, placed, mods, slot, p), p)


def bed_edge_squares(placed, mods, slot, p):
    """Rounded channel corners that lie on the edge of a slot bed: at the top the bed pocket and the
    channel form one straight edge there, so the corner is cut square again from the top down to the
    pocket floor (the rounding stays only below it, flush with the top of the blocks). Without this
    a thin blade would stand between the rounding and the pocket. Returns rectangles."""
    beds = [item_rect(q, mods, slot, p) for q in placed if q["code"] == "SLOT"]
    tol = 1e-3
    out = []
    for rect in passages(placed, mods, slot, p):
        x0, y0, x1, y1 = rect
        rs = _channel_corner_radii(rect, placed, mods, slot, p)
        for (cx, cy, sx, sy), r in zip(((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)), rs):
            if r <= 0:
                continue
            if any(b[0] - tol <= cx <= b[2] + tol and b[1] - tol <= cy <= b[3] + tol for b in beds):
                out.append((min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r)))
    return out


def bed_path(rect, fit, p):
    """Bed rectangle (x0, y0, x1, y1) with rounded corners as a path for Sk.path. fit = largest
    radius per corner (bottom left, bottom right, top right, top left) that still clears the PCB
    outlines (scripts/prepare_slot.py); the radius is min(BedRound, fit). Sharp corner = r 0."""
    x0, y0, x1, y1 = rect
    rs = bed_radii(fit, p)
    k = 1 - 0.7071067811865476
    corners = [(x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)]
    segs, pts = [], []
    for (cx, cy, sx, sy), r in zip(corners, rs):
        if r == 0.0:
            pts.append(((cx, cy), (cx, cy), None))
            continue
        # entry point on the previous edge, exit on the next edge (counter-clockwise)
        horiz_first = (sx == 1 and sy == 1) or (sx == -1 and sy == -1)
        a = (cx, cy + sy * r) if horiz_first else (cx + sx * r, cy)
        b = (cx + sx * r, cy) if horiz_first else (cx, cy + sy * r)
        mid = (cx + sx * r * k, cy + sy * r * k)
        pts.append((a, b, mid))
    for i, (a, b, mid) in enumerate(pts):
        if mid is not None:
            segs.append(("arc", a, mid, b))
        nxt = pts[(i + 1) % 4][0]
        if math.hypot(nxt[0] - b[0], nxt[1] - b[1]) > 1e-6:     # round end: arcs meet
            segs.append(("line", b, nxt))
    return segs


STRAP_INTO = 2.5      # the cradle arc meets the slot face at about 45 degrees there (no thin rib)


def strap_slot_paths(slots, p):
    """Paths of the strap slots (first above the bed, second below): the outer corners are rounded
    (radius half the slot width), the side towards the bed is straight and crosses the bed edge at
    a right angle, so no thin wedge is left between them."""
    r = p["StrapSlot"] / 2
    top, bot = slots
    return [bed_path(top, [0.0, 0.0, r, r], {"BedRound": r}),
            bed_path(bot, [r, r, 0.0, 0.0], {"BedRound": r})]


def strap_rects(q, mods, p):
    """Velcro strap across the battery (along Y): two slots through the board right next to the
    long sides of the bed and the groove on the bottom joining them. Returns (slots, groove)."""
    if not strap_on(p):
        return [], None
    x0, y0, x1, y1 = bed_rect(q, mods, p)
    hl = (p["StrapWidth"] + 1.0) / 2
    t = p["StrapSlot"]
    # the slots reach STRAP_INTO mm into the bed: the cradle arcs curve inwards, so a slot face
    # close to the bed edge would cut them at a flat angle and leave a thin rib
    ov = STRAP_INTO
    slots = [(q["x"] - hl, y1 - ov, q["x"] + hl, y1 + t), (q["x"] - hl, y0 - t, q["x"] + hl, y0 + ov)]
    # the groove is as wide as the slots and ends at their outer edges, so at both ends its walls
    # continue the slot walls straight down to the build plate (no overhanging ledge)
    return slots, (q["x"] - hl, y0 - t, q["x"] + hl, y1 + t)


def strap_groove_path(groove, p):
    """Path of the strap groove: the corners are rounded like the outer corners of the slots
    (radius half the slot width), so at the ends the groove outline matches the slots exactly."""
    r = p["StrapSlot"] / 2
    return bed_path(groove, [r] * 4, {"BedRound": r})
