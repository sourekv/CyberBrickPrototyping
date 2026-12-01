"""Layout of the receiver board - the counterpart of the remote: the receiver with the output parts
(sound module, servos, motors, lights), also the test platform of the sound module. Pure Python
(no Fusion API), shared by the Fusion script CyberBrickReceiver.py and by the scripts in
scripts/ (preview_layout.py receiver, preview_motor_disc.py).
The geometry shared with the other products is in fusion/common/cb_geometry.py.

Board frame (mm): X = right, Y = away from the user, Z = up, bottom of the board Z = 0.

The platform is built in rows, front (near the user) to back:
  1. power: battery 14500 with the switch XA007, or the 3x AAA box (Battery);
  2. receiver: always at least one receiver XA003 + XA004 (RX); per sound module (SoundModules,
     0 = none) its own receiver and the shield of the
     sound module (SND) side by side on the same kind of bed ("receiver position", the boards have
     the same outline and holes), the speaker box (BOX) to the right of the shield;
  3. motors 030 (Motors) lying in holders, LED hubs (LedHubs) each with its RGB LEDs (LedsPerHub);
  4. servos 9g (Servos) standing, shaft up, each in a raised block (ServoBlockHeight) with a pocket
     for the body, the tabs on the top face of the block.
The battery and the speaker box (standing or lying, SpeakerLying) are held by a velcro strap
through two slots, as the battery on the remote (Strap). With a sound module on S4 only
     A receiver has S1..S4; a sound module takes S4 of its receiver, so 1 to 4 servos without the
     sound module and 1 to 3 with it (Servos is limited to what can be connected).
Each row is centred; the board is the bounding rectangle grown by EdgeMargin.

What to edit here: PARAMS (defaults of a new design).
"""
import json
import math
from pathlib import Path

from cb_geometry import *                     # noqa: F401,F403
from cb_geometry import BATTERY_CODES, bed_size, defaults_of, dialog_groups_of

PARAMS = {        # name: (default, unit, comment)
    "SoundModules": (1, "", "Pocet zvukovych modulu, kazdy s vlastnim prijimacem (0 = bez zvukoveho modulu a ozvucnice, jen jeden prijimac)"),
    "SpeakerBox": (30, "ml", "Ozvucnice: 30 nebo 15 ml, 0 = jen reproduktor bez ozvucnice"),
    "SpeakerLying": (0, "", "Ozvucnice: 0 = stoji (reproduktor nahoru), 1 = lezi v kolebce"),
    "Battery": (1, "", "Napajeni: 0 = zadne (z USB), 1 = 14500 7,4 V PC003 s vypinacem XA007, 2 = box 3x AAA XA012"),
    "Servos": (4, "", "Pocet serv 9g, 1 az 4; se zvukovym modulem nejvys 3 (S4 bere zvukovy modul)"),
    "Motors": (2, "", "Pocet motoru 030 v drzacich (M1, M2)"),
    "LedHubs": (2, "", "Pocet LED hubu XA006"),
    "LedsPerHub": (1, "", "Pocet RGBW LED KB003 u kazdeho hubu (1 az 4)"),
    "MotorStanding": (1, "", "Motor 030: 1 = stoji ve vyvysenem bloku hrideli nahoru, kotouc je vodorovne nahore; 0 = lezi na plosce"),
    "MotorBlockHeight": (20.5, "mm", "Vyska bloku motoru nastojato (od spodku desky): plechovka 18,6 mm + vule + dno, vyvody vedou dnem do kanalu"),
    "DiscDiameter": (24.0, "mm", "Kotouc na hrideli motoru: prumer"),
    "DiscThickness": (1.2, "mm", "Kotouc: tloustka"),
    "DiscHubDiameter": (4.5, "mm", "Kotouc: prumer naboje"),
    "DiscHubLength": (6.0, "mm", "Kotouc: delka naboje pod kotoucem; s mezerou 1 mm nad celem motoru konci kotouc u konce hridele (8,4 mm)"),
    "DiscHole": (1.4, "mm", "Kotouc: dira na hridel 1,5 mm (nalisovani; doladit zkusebnim tiskem)"),
    "DiscArms": (3, "", "Kotouc: pocet spiralovych prorezu (smer otaceni)"),
    "DiscSlot": (1.6, "mm", "Kotouc: sirka spiraloveho prorezu"),
    "DiscMark": (1, "", "Kotouc: 1 = jeden zarez na obvodu jako znacka pro mereni otacek"),
    "LedGap": (3.0, "mm", "Mezera mezi luzky LED jednoho hubu (mrizka az 2 x 2)"),
    "ServoBlockHeight": (18.0, "mm", "Vyska vyvyseneho bloku pro servo nastojato (od spodku desky): telo serva pod uchyty ma 16,3 mm, deska je tenci"),
    "ServoBlockWall": (2.4, "mm", "Stena bloku serva kolem kapsy pro telo"),
    "Strap": (1, "", "1 = pasek se suchym zipem pres baterii a ozvucnici: dva otvory vedle luzka a drazka zespodu (jako u ovladace)"),
    "StrapWidth": (14.0, "mm", "Sirka pasku se suchym zipem (otvor je o 1 mm delsi)"),
    "StrapSlot": (2.0, "mm", "Sirka otvoru pro pasek"),
    "StrapDepth": (1.5, "mm", "Hloubka drazky pro pasek na spodku desky"),
    "BatteryChamfer": (1.0, "mm", "Zkoseni horni hrany luzka baterie a otvoru pro pasek (0 = bez)"),
    "StrapRound": (0.8, "mm", "Zaobleni hrany, pres kterou se pasek ohyba do drazky (0 = bez)"),
    "BoardThickness": (10.0, "mm", "Tloustka desky"),
    "FloorThickness": (1.2, "mm", "Nejmensi tloustka dna pod dutinami"),
    "CableGap": (4.5, "mm", "Mezera pod deskami prijimace a stitu pro kabel"),
    "Clearance": (0.3, "mm", "Vule kolem desek plosnych spoju a dilu"),
    "BedRound": (3.0, "mm", "Zaobleni vnejsich rohu luzek"),
    "ScrewHoleDiameter": (2.2, "mm", "Prumer diry pro sroub M2,5 (rezani zavitu do plastu)"),
    "ScrewHoleDepth": (6.0, "mm", "Hloubka diry pro sroub"),
    "ModuleGap": (7.0, "mm", "Mezera mezi luzky (vede v ni kanal pro kabely)"),
    "RowGap": (10.0, "mm", "Mezera mezi radami (kanal pro kabely napric deskou)"),
    "EdgeMargin": (5.0, "mm", "Okraj desky kolem luzek"),
    "EdgeChamfer": (1.0, "mm", "Zkoseni horni a spodni obvodove hrany desky (0 = bez zkoseni)"),
    "ShowModules": (1, "", "Ukazka osazeni: 0 = jen deska, 1 = zjednodusene meshe"),
    "TestPiece": (1, "", "Zkusebni dily vedle desky: 0 = zadne, 1 = pozice prijimace a kotouce motoru (dira -0,1 / 0 / +0,1 mm)"),
}

DIALOG_LABELS = {
    "SoundModules": "Zvukové moduly", "SpeakerBox": "Ozvučnice", "SpeakerLying": "Ozvučnice leží",
    "Battery": "Napájení", "Servos": "Serva", "Motors": "Motory 030", "LedHubs": "LED huby",
    "LedsPerHub": "LED u hubu", "ServoBlockHeight": "Výška bloku serva", "ServoBlockWall": "Stěna bloku serva",
    "Strap": "Pásek přes baterii a ozvučnici", "StrapWidth": "Šířka pásku", "StrapSlot": "Šířka otvoru pro pásek",
    "StrapDepth": "Hloubka drážky pro pásek", "BatteryChamfer": "Zkosení lůžka baterie",
    "StrapRound": "Zaoblení hrany pro pásek", "MotorStanding": "Motor nastojato (kotouč nahoře)",
    "MotorBlockHeight": "Výška bloku motoru", "DiscDiameter": "Průměr kotouče", "DiscThickness": "Tloušťka kotouče",
    "DiscHubDiameter": "Průměr náboje kotouče", "DiscHubLength": "Délka náboje kotouče",
    "DiscHole": "Díra kotouče na hřídel", "DiscArms": "Spirálové průřezy kotouče", "DiscSlot": "Šířka průřezu",
    "DiscMark": "Zářez na obvodu kotouče", "LedGap": "Mezera mezi LED", "ShowModules": "Ukázka osazení", "TestPiece": "Zkušební díly",
    "BoardThickness": "Tloušťka desky", "FloorThickness": "Nejmenší tloušťka dna",
    "CableGap": "Mezera pro kabel pod moduly", "Clearance": "Vůle kolem desek",
    "BedRound": "Zaoblení rohů lůžek", "ScrewHoleDiameter": "Díra pro šroub M2,5",
    "ScrewHoleDepth": "Hloubka díry pro šroub", "ModuleGap": "Mezera mezi lůžky",
    "RowGap": "Mezera mezi řadami", "EdgeMargin": "Okraj desky", "EdgeChamfer": "Zkosení obvodu desky",
}
DIALOG_CHOICES = {
    "Battery": ["žádné (USB)", "14500 7,4 V s vypínačem", "box 3x AAA (vypínač vestavěný)"],
    "ShowModules": ["ne, jen deska", "zjednodušené meshe"],
    "TestPiece": ["žádné", "pozice přijímače a kotouče motoru"],
    "SpeakerBox": ["žádná (jen reproduktor)", "15 ml", "30 ml"],
}
DIALOG_CHOICE_VALUES = {"SpeakerBox": [0, 15, 30]}     # the items stand for these values, not 0, 1, 2
DIALOG_CHECKS = ["SpeakerLying", "Strap", "MotorStanding", "DiscMark"]
DIALOG_LIMITS = {"SoundModules": (0, 3), "Servos": (1, 4), "Motors": (0, 2), "LedHubs": (0, 4),
                 "LedsPerHub": (1, 4), "DiscArms": (0, 6)}
DIALOG_GROUPS = [
    ("Sestava", True, ["SoundModules", "SpeakerBox", "SpeakerLying", "Battery", "Servos", "Motors",
                       "MotorStanding", "LedHubs", "LedsPerHub", "ShowModules", "TestPiece"]),
    ("Výroba (podle zkušebního tisku)", False, ["ScrewHoleDiameter", "Clearance", "StrapWidth", "StrapSlot",
                                                "StrapDepth", "BatteryChamfer", "EdgeChamfer", "BedRound",
                                                "StrapRound", "DiscHole"]),
    ("Rozměry a tvar (měnit jen výjimečně)", False, []),
]


def dialog_groups():
    return dialog_groups_of(DIALOG_GROUPS, PARAMS)


def defaults():
    return defaults_of(PARAMS)


SOUND_DIR = Path(__file__).resolve().parent.parent.parent / "podklady" / "sound"


def extra_mods(sound_dir=SOUND_DIR):
    """Module records of the sound module shield (SND) and the speaker boxes (BOX15, BOX30) from
    the data taken over by scripts/import_sound.py, in the same form as moduly.json."""
    sh = json.loads((Path(sound_dir) / "shield.json").read_text(encoding="utf-8"))
    xs = [x for x, _ in sh["board"]["outline"]]
    ys = [y for _, y in sh["board"]["outline"]]
    usb = sh["zero"]["usb_c"]
    mods = {"SND": {
        "label": "Stit zvukoveho modulu rev A", "kind": "pcb", "w": round(max(xs) - min(xs), 2),
        "h": round(max(ys) - min(ys), 2), "pcb_t": 1.6,
        "below": round(-sh["heights"]["parts_bottom_z"], 2), "above": round(sh["zero"]["z_top"] + 2.0, 2),
        "holes": [[h["x"], h["y"], h["d"]] for h in sh["holes"]],
        "connectors": sh["connectors"], "usb_c": usb, "outline": sh["board"]["outline"]}}
    box = json.loads((Path(sound_dir) / "speaker_box.json").read_text(encoding="utf-8"))
    for ml, b in box["boxes_ml"].items():
        mods[f"BOX{ml}"] = {"label": f"Ozvucnice {ml} ml", "kind": "speaker", "d": b["outer_d"],
                            "thread_d": b["thread_d"], "cap_d": box["cap"]["d"], "len": b["with_cap_h"],
                            "w": box["cap"]["d"], "h": box["cap"]["d"], "below": 0.0, "above": b["with_cap_h"],
                            "holes": []}
    return mods


def _n(p, k):
    return max(0, int(round(p.get(k, 0))))


def servo_count(p):
    """Servos that can be connected, 1 to 4: each receiver has S1..S4 and a sound module takes S4 of
    its receiver, so with a sound module at most 3."""
    n = max(1, min(4, _n(p, "Servos")))
    return min(n, 4 * receivers(p) - _n(p, "SoundModules"))


def receivers(p):
    """Number of receivers: one for each sound module, at least one."""
    return max(1, _n(p, "SoundModules"))


def item_size(code, mods, p, turn=False):
    """(w, h) of the bed of an item, in the board frame."""
    c = p["Clearance"]
    if code.startswith("LEDG"):              # the LEDs of one hub: a grid of up to 2 x 2
        n = int(code[4:])
        w, h = bed_size(mods["LED"], p)
        cols, rws = min(n, 2), (n + 1) // 2
        return cols * w + (cols - 1) * p["LedGap"], rws * h + (rws - 1) * p["LedGap"]
    m = mods[code]
    if code.startswith("BOX"):
        if int(round(p.get("SpeakerLying", 0))):
            w, h = m["len"] + 2 * c, m["cap_d"] + 2 * c
        else:
            w = h = m["cap_d"] + 2 * c
    elif code == "SRV":
        w, h = m["tab"]["span"] + 2 * c, m["h"] + 2 * c
    elif code == "MOT" and motor_standing(p):    # pocket for the can, shaft up
        w, h = m["can"]["d"] + 2 * c, m["can"]["flats"] + 2 * c
    elif code == "MOT":
        x0, _, x1, _ = m["xy_extent"]
        w, h = x1 - x0 + 2 * c, m["h"] + 2 * c
    else:
        w, h = bed_size(m, p)
    return (h, w) if turn else (w, h)


STRAPPED = ("BAT", "AAA", "BOX15", "BOX30")      # held by the velcro strap


def servo_block(q, p):
    """Raised block of a standing servo (x0, y0, x1, y1): the pocket for the body under the tabs
    plus a wall; the tabs lie on its top face (ServoBlockHeight)."""
    t = p["ServoBlockWall"]
    return (q["x"] - q["w"] / 2 - t, q["y"] - q["h"] / 2 - t, q["x"] + q["w"] / 2 + t, q["y"] + q["h"] / 2 + t)


def motor_standing(p):
    return int(round(p.get("MotorStanding", 0))) == 1


def motor_disc_slot(q, mods, p):
    """Lying motor: the upright disc in front of the motor and the slot in the board it dips into.
    Returns {"disc": (x0, x1, y0, y1), "slot": (x0, y0, x1, y1), "depth": mm below the top face};
    the motor lies on a flat on the top face, the shaft axis is flats / 2 above it."""
    m = mods["MOT"]
    face = q["x"] + q.get("mx", 0.0) + m["w"] / 2           # front face of the can (shaft at +x)
    x0 = face + 1.0 + p["DiscHubLength"]                     # hub 1 mm in front of the face
    x1 = x0 + p["DiscThickness"]
    R = p["DiscDiameter"] / 2
    depth = max(0.0, R + 1.0 - m["can"]["flats"] / 2)
    return {"disc": (x0, x1, q["y"] - R, q["y"] + R), "depth": depth,
            "slot": (x0 - 1.0, q["y"] - R - 1.0, x1 + 1.0, q["y"] + R + 1.0)}


def motor_block(q, p):
    """Raised block of a standing motor (x0, y0, x1, y1): pocket for the can plus the wall."""
    t = p["ServoBlockWall"]
    return (q["x"] - q["w"] / 2 - t, q["y"] - q["h"] / 2 - t, q["x"] + q["w"] / 2 + t, q["y"] + q["h"] / 2 + t)


def disc_shapes(p, n=40):
    """Disc on the shaft of a 030 motor, seen along the shaft (mm, centre = shaft axis):
    {"outline": [(x, y)] with the rim notch, "hole": d, "hub": d, "slots": [[(x, y)], ...]}.
    The spiral slots go through the disc: turning, they seem to run in or out, which shows the
    direction; the single rim notch is the mark for counting turns (slow motion video, strobe,
    optical tachometer)."""
    R = p["DiscDiameter"] / 2
    r_hub = p["DiscHubDiameter"] / 2
    w = p["DiscSlot"]
    r0, r1 = r_hub + 1.2 + w / 2, R - 1.5 - w / 2
    sweep = math.radians(150.0)
    k = math.log(r1 / r0) / sweep               # log spiral r = r0 e^(k t)
    slots = []
    for a in range(max(0, int(round(p.get("DiscArms", 3))))):
        a0 = 2 * math.pi * a / max(1, int(round(p["DiscArms"])))
        left, right = [], []
        for i in range(n + 1):
            t = sweep * i / n
            r = r0 * math.exp(k * t)
            ang = a0 + t
            # unit normal of the spiral: tangent direction is (k, 1) in (r, r*theta) coordinates
            tr, tt = k, 1.0
            ln = math.hypot(tr, tt)
            nr, nt = -tt / ln, tr / ln
            for side, s in ((left, 1), (right, -1)):
                rr, aa = r + s * nr * w / 2, ang + s * nt * w / 2 / r
                side.append((rr * math.cos(aa), rr * math.sin(aa)))
        slots.append(left + right[::-1])
    outline = []
    notch = int(round(p.get("DiscMark", 1))) == 1
    nw, nd = math.radians(14.0), 2.5
    for i in range(361):
        a = math.radians(i)
        r = R - nd if notch and (a < nw / 2 or a > 2 * math.pi - nw / 2) else R
        outline.append((r * math.cos(a), r * math.sin(a)))
    return {"outline": outline, "hole": p["DiscHole"], "hub": p["DiscHubDiameter"], "slots": slots}


def envelope_pad(code, p, mods):
    """(x, y) the item takes beyond its bed: the wall of the servo block, the disc of a motor,
    the strap slots."""
    if code == "SRV":
        return p["ServoBlockWall"], p["ServoBlockWall"]
    if code == "MOT":
        c = p["Clearance"]
        can = mods["MOT"]["can"]
        half = p["DiscDiameter"] / 2 + 1.0           # the disc needs 1 mm free around it
        if motor_standing(p):                       # block wall around the can, the disc on top
            return (max(p["ServoBlockWall"], half - (can["d"] / 2 + c)),
                    max(p["ServoBlockWall"], half - (can["flats"] / 2 + c)))
        return 0.0, max(0.0, half - (can["d"] / 2 + c))   # upright disc in front of the motor
    if code in STRAPPED and strap_on(p):
        return 0.0, p["StrapSlot"]
    return 0.0, 0.0


def item_strap(q, p):
    """Velcro strap across a battery or speaker box (along Y), as on the remote (cb_geometry
    strap_rects): two slots next to the long sides of the bed and the groove on the bottom.
    Returns (slots, groove) or ([], None)."""
    if not strap_on(p) or q["code"] not in STRAPPED:
        return [], None
    x0, y0, x1, y1 = q["x"] - q["w"] / 2, q["y"] - q["h"] / 2, q["x"] + q["w"] / 2, q["y"] + q["h"] / 2
    hl = (p["StrapWidth"] + 1.0) / 2
    t = p["StrapSlot"]
    ov = STRAP_INTO
    slots = [(q["x"] - hl, y1 - ov, q["x"] + hl, y1 + t), (q["x"] - hl, y0 - t, q["x"] + hl, y0 + ov)]
    return slots, (q["x"] - hl, y0 - t, q["x"] + hl, y1 + t)


POST_R = 2.8          # corner posts of the receiver position, around the screw holes
CAVITY_MARGIN = 0.5   # free space under the lowest part of the receiver
PCB_CODES = ("RX", "SND")


def receiver_bed(q, mods, p):
    """Receiver position (the receiver XA003 + XA004 and the shield of the sound module have the same
    outline and holes): the board lies on four corner posts CableGap above the top face, the cable
    runs under it between the posts; the XA003 core hangs into a cavity in the board.
    Returns {"cavity": (x0, y0, x1, y1), "depth": mm below the top face, "short": mm missing,
    "posts": [(x, y)], "post_r", "seat": z of the bottom of the PCB, "holes": [(x, y)]}."""
    m = mods[q["code"]]
    c = p["Clearance"]
    H = p["BoardThickness"]
    below = max(mods[k]["below"] for k in PCB_CODES if k in mods)
    need = max(0.0, below + CAVITY_MARGIN - p["CableGap"])
    depth = min(need, H - p["FloorThickness"])
    holes = [(q["x"] + x, q["y"] + y) for x, y, _ in m["holes"]]
    cav = (q["x"] - m["w"] / 2 - c, q["y"] - m["h"] / 2 - c, q["x"] + m["w"] / 2 + c, q["y"] + m["h"] / 2 + c)
    # each post: a circle around the hole joined with the square to the nearest cavity corner, so no
    # thin gap stays between the post and the wall (0.9 mm from the XA003 core, scripts check)
    corners = []
    for hx, hy in holes:
        cx = cav[0] if hx < q["x"] else cav[2]
        cy = cav[1] if hy < q["y"] else cav[3]
        corners.append((min(hx, cx), min(hy, cy), max(hx, cx), max(hy, cy)))
    return {"cavity": cav, "depth": depth, "short": need - depth, "posts": holes, "post_r": POST_R,
            "post_corners": corners, "seat": H + p["CableGap"], "holes": holes}


TEST_NAMES = {"RX": "Pozice_prijimace", "DISC": "Kotouc"}
DISC_STEPS = (-0.1, 0.0, 0.1)      # test discs: hole DiscHole + step


def test_pieces(mods, p):
    """Codes of the test pieces printed next to the board (TestPiece)."""
    if not _n(p, "TestPiece"):
        return []
    return ["RX", "DISC"]


def disc_hole_steps(p):
    return [round(p["DiscHole"] + s, 3) for s in DISC_STEPS]


def disc_marks(k, p):
    """k small bumps (d 1 mm) near the rim opposite the notch: the number of the test disc (1 =
    smallest hole), readable after printing. Returns [(x, y)] around the disc centre."""
    r = p["DiscDiameter"] / 2 - 0.9
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in
            (180.0 + 12.0 * (i - (k - 1) / 2) for i in range(k))]


def rows(mods, p):
    """Rows front to back, each a list of [(code, label, turn)]."""
    out = []
    bat = BATTERY_CODES.get(_n(p, "Battery"))
    if bat == "BAT":
        out.append([("BAT", "baterie 14500", False), ("SW", "vypinac", False)])
    elif bat == "AAA":
        out.append([("AAA", "box 3x AAA", False)])
    box = f"BOX{_n(p, 'SpeakerBox')}" if _n(p, "SpeakerBox") else None
    for i in range(receivers(p)):
        r = [("RX", f"prijimac {i + 1}", False)]
        if i < _n(p, "SoundModules"):          # the speaker box only with a sound module
            r.append(("SND", f"zvukovy modul {i + 1}", False))
            if box and box in mods:
                r.append((box, f"ozvucnice {_n(p, 'SpeakerBox')} ml", False))
        out.append(r)
    r = [("MOT", f"M{i + 1}", False) for i in range(_n(p, "Motors"))]
    for i in range(_n(p, "LedHubs")):
        r.append(("LH", f"LED hub {i + 1}", True))
        r.append((f"LEDG{min(4, max(1, _n(p, 'LedsPerHub')))}", "LED", False))
    if r:
        out.append(r)
    r = [("SRV", f"S{i + 1}", False) for i in range(servo_count(p))]
    if r:
        out.append(r)
    return out


def layout(mods, p, test=None):
    """Return placements [{code, label, x, y, w, h, turn}] (x, y = centre of the bed) and the
    board outline (rectangle grown by EdgeMargin, rounded corners)."""
    if test:
        rws = [[(test, test, False)]]
    else:
        rws = rows(mods, p)
    gap, rgap = p["ModuleGap"], p.get("RowGap", p["ModuleGap"])
    placed = []
    y = 0.0
    for r in rws:
        sizes = [item_size(c, mods, p, t) for c, _, t in r]
        pads = [envelope_pad(c, p, mods) for c, _, _ in r]
        env = [(w + 2 * px, h + 2 * py) for (w, h), (px, py) in zip(sizes, pads)]
        width = sum(w for w, _ in env) + gap * (len(r) - 1)
        rh = max(h for _, h in env)
        x = -width / 2
        for (code, label, turn), (w, h), (ew, _) in zip(r, sizes, env):
            q = {"code": code, "label": label, "x": x + ew / 2, "y": y + rh / 2, "w": w, "h": h, "turn": turn}
            if code.startswith("LEDG"):          # expand into the single LED beds
                lw, lh = bed_size(mods["LED"], p)
                for i in range(int(code[4:])):
                    placed.append({"code": "LED", "label": "LED", "turn": False, "w": lw, "h": lh,
                                   "x": q["x"] - w / 2 + lw / 2 + (i % 2) * (lw + p["LedGap"]),
                                   "y": q["y"] + h / 2 - lh / 2 - (i // 2) * (lh + p["LedGap"])})
                x += ew + gap
                continue
            if code == "MOT" and not motor_standing(p):   # origin = middle of the can, bed also holds shaft and leads
                ex = mods[code]["xy_extent"]
                q["mx"] = -(ex[0] + ex[2]) / 2
            placed.append(q)
            x += ew + gap
        y += rh + rgap
    if not placed:
        raise ValueError("Neni co rozmistit - vsechny pocty jsou 0.")
    def env(q):
        px, py = envelope_pad(q["code"], p, mods)
        return (q["x"] - q["w"] / 2 - px, q["y"] - q["h"] / 2 - py, q["x"] + q["w"] / 2 + px, q["y"] + q["h"] / 2 + py)
    x0 = min(env(q)[0] for q in placed)
    y0 = min(env(q)[1] for q in placed)
    x1 = max(env(q)[2] for q in placed)
    y1 = max(env(q)[3] for q in placed)
    dx, dy = -(x0 + x1) / 2, -(y0 + y1) / 2
    for q in placed:
        q["x"] += dx
        q["y"] += dy
    rect = {"code": "_", "x": 0.0, "y": 0.0}
    m = {"_": {"w": x1 - x0 - 2 * p["Clearance"], "h": y1 - y0 - 2 * p["Clearance"]}}
    return placed, outline([rect], m, None, p)
