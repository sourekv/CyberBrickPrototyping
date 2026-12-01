"""Layout of the receiver board - the counterpart of the remote: the receiver with the output parts
(sound module, servos, motors, lights), also the test platform of the sound module. Pure Python
(no Fusion API), shared by the Fusion script CyberBrickReceiver.py and by the scripts in
scripts/ (preview_layout.py receiver, preview_motor_disc.py).
The geometry shared with the other products is in fusion/common/cb_geometry.py.

Board frame (mm): X = right, Y = away from the user, Z = up, bottom of the board Z = 0.

Build (decided 2026-12-01, variant C): a thin base plate (BoardThickness) with a rim on top along
the outline (RimHeight, RimWidth); everything that holds the parts stands up from the plate
(holders), nothing is cut into it, so the cables lie on the plate between the holders by the
shortest way (their lengths are not known: the layout is kept compact, the receiver in the middle).
Holders (holders()):
  - receiver XA003 + XA004 and the shield of the sound module (same outline and holes): as on the
    remote, two raised blocks left and right, each of two posts with screw holes joined by a bar,
    open in front and at the back; the PCB high enough above the plate for the XA003 core;
  - power switch XA007: a post with the screw hole and two support posts;
  - battery 14500 / 3x AAA box: low walls along the long sides and an end stop, velcro strap
    through two slots in the plate next to the walls and a groove on the bottom;
  - speaker box: standing in a ring (no strap: it cannot hold a standing box), or lying in two
    saddles with the strap as for the battery;
  - servo 9g: a block with a pocket for the body, the tabs on its top with screw holes, a window
    for the cable;
  - motor 030 standing: a tower, the can on a ledge, the end bell and the connector below it, a
    window at the bottom for the cable, the disc on the shaft above; lying: a pedestal and an arch;
  - LED hub XA006: two pads with the screw hole; LED KB003: a low frame with a gap for the cable.

Rows front (near the user) to back:
  1. power: battery 14500 with the switch XA007, or the 3x AAA box (Battery);
  2. receiver: always at least one receiver (RX, turned by 180 degrees: its power connector faces the
     power row); per sound module (SoundModules, 0 = none) its own
     receiver, the shield of the sound module (SND) and the speaker box (BOX) to the right;
  3. motors 030 (Motors), LED hubs (LedHubs) each with its LEDs (LedsPerHub);
  4. servos 9g (Servos): a receiver has S1..S4, a sound module takes S4 of its receiver, so 1 to 4
     servos without the sound module and 1 to 3 with it.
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
    "SpeakerLying": (0, "", "Ozvucnice: 0 = stoji v prstenci (reproduktor nahoru), 1 = lezi ve dvou sedlech"),
    "Battery": (1, "", "Napajeni: 0 = zadne (z USB), 1 = 14500 7,4 V PC003 s vypinacem XA007, 2 = box 3x AAA XA012"),
    "Servos": (3, "", "Pocet serv 9g: bez zvukoveho modulu 1 az 4, s jednim zvukovym modulem 1 az 3 (S4 bere zvukovy modul)"),
    "Motors": (2, "", "Pocet motoru 030 v drzacich (M1, M2)"),
    "LedHubs": (2, "", "Pocet LED hubu XA006"),
    "LedsPerHub": (1, "", "Pocet RGBW LED KB003 u kazdeho hubu (1 az 4)"),
    "MotorStanding": (1, "", "Motor 030: 1 = stoji ve vezi hrideli nahoru, kotouc je vodorovne nahore; 0 = lezi na podstavci pod obloukem"),
    "MotorBlockHeight": (31.0, "mm", "Vyska veze motoru nastojato nad deskou: pod plechovkou je zadni vicko a konektor (10,7 mm) a rimsa 2 mm, plechovka 18,6 mm"),
    "DiscDiameter": (24.0, "mm", "Kotouc na hrideli motoru: prumer"),
    "DiscThickness": (1.2, "mm", "Kotouc: tloustka"),
    "DiscHubDiameter": (4.5, "mm", "Kotouc: prumer naboje"),
    "DiscHubLength": (6.0, "mm", "Kotouc: delka naboje pod kotoucem; s mezerou 1 mm nad celem motoru konci kotouc u konce hridele (8,4 mm)"),
    "DiscHole": (1.4, "mm", "Kotouc: dira na hridel 1,5 mm (nalisovani; doladit zkusebnim tiskem)"),
    "DiscArms": (3, "", "Kotouc: pocet spiralovych prorezu (smer otaceni)"),
    "DiscSlot": (1.6, "mm", "Kotouc: sirka spiraloveho prorezu"),
    "DiscMark": (1, "", "Kotouc: 1 = jeden zarez na obvodu jako znacka pro mereni otacek"),
    "LedGap": (3.0, "mm", "Mezera mezi rameckami LED jednoho hubu (mrizka az 2 x 2)"),
    "ServoBlockHeight": (17.0, "mm", "Vyska bloku serva nad deskou: telo serva pod uchyty ma 16,3 mm"),
    "HolderWall": (2.4, "mm", "Stena drzaku (blok serva, vez motoru, steny baterie, prstenec a sedla ozvucnice)"),
    "BatteryWall": (6.0, "mm", "Vyska sten u baterie a prstence ozvucnice nad deskou"),
    "Strap": (1, "", "1 = pasek se suchym zipem pres baterii a lezici ozvucnici: dva otvory v desce vedle sten a drazka zespodu (stojici ozvucnice drzi jen v prstenci)"),
    "StrapWidth": (14.0, "mm", "Sirka pasku se suchym zipem (otvor je o 1 mm delsi)"),
    "StrapSlot": (2.0, "mm", "Sirka otvoru pro pasek"),
    "StrapDepth": (1.5, "mm", "Hloubka drazky pro pasek na spodku desky"),
    "BatteryChamfer": (1.0, "mm", "Zkoseni horni hrany otvoru pro pasek (0 = bez), jako na ovladaci"),
    "StrapRound": (0.8, "mm", "Zaobleni hrany, pres kterou se pasek ohyba do drazky (0 = bez), jako na ovladaci"),
    "BoardThickness": (3.0, "mm", "Tloustka zakladni desky"),
    "RimHeight": (6.0, "mm", "Vyska okraje desky nad deskou (0 = bez okraje)"),
    "RimWidth": (2.4, "mm", "Sirka okraje desky"),
    "Clearance": (0.3, "mm", "Vule kolem desek plosnych spoju a dilu"),
    "ScrewHoleDiameter": (2.2, "mm", "Prumer diry pro sroub M2,5 (rezani zavitu do plastu)"),
    "ScrewHoleDepth": (6.0, "mm", "Hloubka diry pro sroub"),
    "ModuleGap": (5.0, "mm", "Mezera mezi drzaky v rade (kabely co nejkratsi)"),
    "RowGap": (6.0, "mm", "Mezera mezi radami (kabely co nejkratsi)"),
    "EdgeMargin": (5.0, "mm", "Okraj desky kolem drzaku (vcetne okraje RimWidth)"),
    "EdgeChamfer": (1.0, "mm", "Zkoseni horni a spodni obvodove hrany desky (0 = bez zkoseni)"),
    "ShowModules": (1, "", "Ukazka osazeni: 0 = jen deska, 1 = zjednodusene meshe"),
    "TestPiece": (1, "", "Zkusebni dily vedle desky: 0 = zadne, 1 = pozice prijimace, blok serva, drzak motoru a kotouce motoru (dira -0,1 / 0 / +0,1 mm)"),
}

DIALOG_LABELS = {
    "SoundModules": "Zvukové moduly", "SpeakerBox": "Ozvučnice", "SpeakerLying": "Ozvučnice leží",
    "Battery": "Napájení", "Servos": "Serva", "Motors": "Motory 030", "LedHubs": "LED huby",
    "LedsPerHub": "LED u hubu", "ServoBlockHeight": "Výška bloku serva", "HolderWall": "Stěna držáků",
    "BatteryWall": "Výška stěn u baterie a ozvučnice",
    "Strap": "Pásek přes baterii a ozvučnici", "StrapWidth": "Šířka pásku", "StrapSlot": "Šířka otvoru pro pásek",
    "StrapDepth": "Hloubka drážky pro pásek", "BatteryChamfer": "Zkosení otvorů pro pásek",
    "StrapRound": "Zaoblení hrany pro pásek", "MotorStanding": "Motor nastojato (kotouč nahoře)",
    "MotorBlockHeight": "Výška věže motoru", "DiscDiameter": "Průměr kotouče", "DiscThickness": "Tloušťka kotouče",
    "DiscHubDiameter": "Průměr náboje kotouče", "DiscHubLength": "Délka náboje kotouče",
    "DiscHole": "Díra kotouče na hřídel", "DiscArms": "Spirálové průřezy kotouče", "DiscSlot": "Šířka průřezu",
    "DiscMark": "Zářez na obvodu kotouče", "LedGap": "Mezera mezi LED", "ShowModules": "Ukázka osazení",
    "TestPiece": "Zkušební díly", "BoardThickness": "Tloušťka desky", "RimHeight": "Výška okraje desky",
    "RimWidth": "Šířka okraje desky", "Clearance": "Vůle kolem desek",
    "ScrewHoleDiameter": "Díra pro šroub M2,5", "ScrewHoleDepth": "Hloubka díry pro šroub",
    "ModuleGap": "Mezera mezi držáky", "RowGap": "Mezera mezi řadami", "EdgeMargin": "Okraj desky",
    "EdgeChamfer": "Zkosení obvodu desky",
}
DIALOG_CHOICES = {
    "Battery": ["žádné (USB)", "14500 7,4 V s vypínačem", "box 3x AAA (vypínač vestavěný)"],
    "ShowModules": ["ne, jen deska", "zjednodušené meshe"],
    "TestPiece": ["žádné", "přijímač, servo, motor a kotouče"],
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
                                                "StrapDepth", "BatteryChamfer", "StrapRound", "EdgeChamfer",
                                                "DiscHole"]),
    ("Rozměry a tvar (měnit jen výjimečně)", False, []),
]


def dialog_limits(vals):
    """Limits that depend on other values: the servos that can be connected (servo_count). The window
    moves a value outside back (the spinner itself keeps DIALOG_LIMITS)."""
    return {"Servos": (1, max(1, min(4, 4 * receivers(vals) - _n(vals, "SoundModules"))))}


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
        "connectors": sh["connectors"], "usb_c": usb, "outline": sh["board"]["outline"],
        # mesh of the shield with its parts from KiCad (made by scripts/import_sound.py, only local),
        # relative to fusion/common/moduly like the other preview meshes
        "preview": "../../../podklady/sound/shield.stl"}}
    box = json.loads((Path(sound_dir) / "speaker_box.json").read_text(encoding="utf-8"))
    for ml, b in box["boxes_ml"].items():
        mods[f"BOX{ml}"] = {"label": f"Ozvucnice {ml} ml", "kind": "speaker", "d": b["outer_d"],
                            "thread_d": b["thread_d"], "cap_d": box["cap"]["d"], "len": b["with_cap_h"],
                            "body_len": b["total_h"],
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


def motor_standing(p):
    return int(round(p.get("MotorStanding", 0))) == 1


def item_size(code, mods, p, turn=False):
    """(w, h) of the bed of an item (the part with its clearance), in the board frame."""
    c = p["Clearance"]
    if code.startswith("LEDG"):              # the LEDs of one hub: a grid of up to 2 x 2
        n = int(code[4:])
        w, h = bed_size(mods["LED"], p)
        w, h = w + 2 * LED_WALL, h + 2 * LED_WALL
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


STRAPPED = ("BAT", "AAA", "BOX15", "BOX30")      # held by the velcro strap (the box only lying)


def strapped(code, p):
    """The item is held by the velcro strap: the battery, and the speaker box only when it lies
    (standing, the strap cannot hold it; it stands in its ring)."""
    if not strap_on(p) or code not in STRAPPED:
        return False
    return not code.startswith("BOX") or int(round(p.get("SpeakerLying", 0))) == 1
PCB_CODES = ("RX", "SND")
POST_R = 2.8            # posts with a screw hole
SUPPORT_R = 1.5         # support posts without a hole
SEAT_MARGIN = 0.5       # free space under the lowest part of a PCB
SERVO_HOLES = (13.36, 0.0)   # screw holes of the servo tabs (x, y) from the servo axis, from the CAD
SERVO_HOLE_D = 1.6      # self tapping screw of the servo
SERVO_CABLE_W = 5.0     # window for the servo cable in the block wall
MOT_REAR = 10.7         # end bell and connector below the can of a standing motor
MOT_LEDGE = 2.0         # ledge carrying the can
MOT_PEDESTAL = 7.0      # lying motor: the disc (r 12) needs the shaft this high above the plate
LED_WALL = 1.2          # frame around an LED
LED_FRAME_H = 2.0
LED_CABLE_GAP = 3.0     # gap in the LED frame for the IDC cable
HUB_PAD_H = 2.0         # pads under the LED hub
HUB_CONN_H = 3.5        # top of the IDC connectors of the LED hub above its PCB bottom (from the CAD)
SADDLE_W = 6.0          # saddle of a lying speaker box, along the box
STRAP_GAP = 1.0         # between the battery wall and the strap slot


def battery_wall_side(code, mods):
    """End of the battery bed closed by the end stop: the end away from the wires."""
    return -1 if mods[code].get("wire_side", "+x") == "+x" else 1


def envelope_pad(code, p, mods):
    """(x, y) the item takes beyond its bed: walls, the disc of a motor, the strap slots."""
    wall = p["HolderWall"]
    strap = p["StrapSlot"] if strapped(code, p) else 0.0
    if code == "SRV":
        return wall, wall
    if code == "MOT":
        c = p["Clearance"]
        can = mods["MOT"]["can"]
        half = p["DiscDiameter"] / 2 + 1.0           # the disc needs 1 mm free around it
        if motor_standing(p):
            return (max(wall, half - (can["d"] / 2 + c)), max(wall, half - (can["flats"] / 2 + c)))
        return 0.0, max(wall, half - (can["d"] / 2 + c))
    if code in ("BAT", "AAA"):
        return wall, wall + (STRAP_GAP + strap if strap else 0.0)
    if strapped(code, p):
        return 0.0, strap
    return 0.0, 0.0


def item_strap(q, p, mods=None):
    """Velcro strap across a battery or speaker box (along Y): two slots through the plate just
    outside the walls of the bed and the groove on the bottom joining them.
    Returns (slots, groove) or ([], None)."""
    if not strapped(q["code"], p):
        return [], None
    x = q["x"]
    if q["code"].startswith("BOX") and int(round(p.get("SpeakerLying", 0))) and mods:
        x = q["x"] - q["w"] / 2 + mods[q["code"]]["body_len"] / 2     # across the middle of the body
    y0, y1 = q["y"] - q["h"] / 2, q["y"] + q["h"] / 2
    if q["code"] in ("BAT", "AAA"):          # a gap after the wall: the slot edge gets its own chamfer
        y0, y1 = y0 - p["HolderWall"] - STRAP_GAP, y1 + p["HolderWall"] + STRAP_GAP
    hl = (p["StrapWidth"] + 1.0) / 2
    t = p["StrapSlot"]
    slots = [(x - hl, y1, x + hl, y1 + t), (x - hl, y0 - t, x + hl, y0)]
    return slots, (x - hl, y0 - t, x + hl, y1 + t)


def receiver_seat(mods, p):
    """Height of the bottom of the receiver PCBs: the XA003 core (10.7 mm below) above the plate."""
    below = max(mods[k]["below"] for k in PCB_CODES if k in mods)
    return p["BoardThickness"] + below + SEAT_MARGIN


def can_shape(x, y, p, mods, n=48):
    """Pocket for the can of a standing motor seen from above: circle d / 2 + c cut by the flats."""
    c = p["Clearance"]
    can = mods["MOT"]["can"]
    r, f = can["d"] / 2 + c, can["flats"] / 2 + c
    a = math.asin(min(1.0, f / r))
    pts = []
    for a0, a1 in ((-a, a), (math.pi - a, math.pi + a)):       # the round sides at +x and -x
        for i in range(n // 2 + 1):
            t = a0 + (a1 - a0) * i / (n // 2)
            pts.append((x + r * math.cos(t), y + r * math.sin(t)))
    return pts


def motor_tower(q, mods, p):
    """Standing motor: heights of the tower above the bottom of the board."""
    H = p["BoardThickness"]
    top = H + p["MotorBlockHeight"]
    ledge = top - (mods["MOT"]["w"] - 0.5)          # the can sticks out 0.5 mm, the disc hub above it
    return {"top": top, "ledge": ledge, "short": H + MOT_REAR + MOT_LEDGE - ledge}


def motor_block(q, p):
    """Outer rectangle of the holder of a standing motor (x0, y0, x1, y1)."""
    t = p["HolderWall"]
    return (q["x"] - q["w"] / 2 - t, q["y"] - q["h"] / 2 - t, q["x"] + q["w"] / 2 + t, q["y"] + q["h"] / 2 + t)


def servo_block(q, p):
    """Outer rectangle of the servo block (x0, y0, x1, y1)."""
    return motor_block(q, p)


def motor_disc(q, mods, p):
    """Lying motor: the upright disc in front of the can (x0, x1, y0, y1) and the shaft height."""
    m = mods["MOT"]
    face = q["x"] + q.get("mx", 0.0) + m["w"] / 2           # front face of the can (shaft at +x)
    x0 = face + 1.0 + p["DiscHubLength"]
    R = p["DiscDiameter"] / 2
    return {"disc": (x0, x0 + p["DiscThickness"], q["y"] - R, q["y"] + R),
            "axis": p["BoardThickness"] + MOT_PEDESTAL + m["can"]["flats"] / 2}


def rot(dx, dy, turn):
    """Offset in the module frame to the board frame (turned by 90 degrees as the preview mesh)."""
    return (dy, -dx) if turn else (dx, dy)


def holders(q, mods, p):
    """Everything printed for one placed item, standing on the plate (Z = BoardThickness):
    {"join": [(shape, z0, z1[, sketch tag])], "cut": [(shape, z0, z1)], "holes": [(x, y, z_top, d)],
     "yz": [(x0, x1, [(y, z)])] (saddles drawn across Y, extruded along X), "seat": z of the part}.
    shape = ("rect", x0, y0, x1, y1) | ("circle", x, y, r) | ("poly", [(x, y)]) | ("path", segs of
    cb_geometry.bed_path); "strap": (slots, groove) for the chamfer and fillet of the strap slots.
    The cuts only open pockets inside the holder's own joins (or go through the plate for the strap)."""
    code = q["code"]
    H = p["BoardThickness"]
    c = p["Clearance"]
    wall = p["HolderWall"]
    x, y, w, h = q["x"], q["y"], q["w"], q["h"]
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    out = {"join": [], "cut": [], "holes": [], "yz": [], "seat": H}
    J, C = out["join"], out["cut"]
    if code in PCB_CODES:
        # as on the remote: two raised blocks, left and right, each one shape of two posts with the
        # screw holes and the bar between them under the PCB edge (0.9 mm from the XA003 core, checked
        # on the CAD); open in front and at the back, the core hangs between the blocks
        m = mods[code]
        seat = receiver_seat(mods, p)
        f = -1.0 if q.get("flip") else 1.0          # turned by 180 degrees
        holes = [(f * hx, f * hy) for hx, hy, _ in m["holes"]]
        for hx, hy in holes:
            J.append((("circle", x + hx, y + hy, POST_R), H, seat))
            out["holes"].append((x + hx, y + hy, seat, p["ScrewHoleDiameter"]))
        xi = max(abs(hx) for hx, _ in holes) + 0.4
        yb = max(abs(hy) for _, hy in holes)
        for s in (-1, 1):
            J.append((("rect", x + min(s * xi, s * m["w"] / 2), y - yb, x + max(s * xi, s * m["w"] / 2), y + yb),
                      H, seat))
        out["seat"] = seat
    elif code == "SW":
        m = mods["SW"]
        seat = H + m["below"] + SEAT_MARGIN
        hx, hy, _ = m["holes"][0]
        J.append((("circle", x + hx, y + hy, POST_R), H, seat))
        out["holes"].append((x + hx, y + hy, seat, p["ScrewHoleDiameter"]))
        sx = -m["w"] / 2 + 2.5 if hx > 0 else m["w"] / 2 - 2.5      # supports at the other end
        for sy in (m["h"] / 2 - 2.5, -m["h"] / 2 + 2.5):
            J.append((("circle", x + sx, y + sy, SUPPORT_R), H, seat))
        out["seat"] = seat
    elif code in ("BAT", "AAA"):
        top = H + p["BatteryWall"]
        J.append((("rect", x0, y1, x1, y1 + wall), H, top))
        J.append((("rect", x0, y0 - wall, x1, y0), H, top))
        if battery_wall_side(code, mods) < 0:
            J.append((("rect", x0 - wall, y0 - wall, x0, y1 + wall), H, top))
        else:
            J.append((("rect", x1, y0 - wall, x1 + wall, y1 + wall), H, top))
    elif code.startswith("BOX"):
        m = mods[code]
        r_in = m["d"] / 2 + c
        if int(round(p.get("SpeakerLying", 0))):
            # two saddles under the body, the cap (bigger) free of the plate
            axis = H + m["cap_d"] / 2 + c + 1.0
            R = r_in
            zt = axis - 0.35 * R
            half = R + wall
            prof = [(y + a, b) for a, b in saddle_profile(R, axis, zt, half, H)]
            bx0 = x0 + c
            for sx in (bx0 + 4.0, bx0 + m["body_len"] - 4.0 - SADDLE_W):
                out["yz"].append((sx, sx + SADDLE_W, prof))
            out["seat"] = axis - R + c
        else:
            top = H + p["BatteryWall"]
            J.append((("circle", x, y, r_in + wall), H, top))
            C.append((("circle", x, y, r_in), H, top))
    elif code == "SRV":
        m = mods["SRV"]
        top = H + p["ServoBlockHeight"]
        bx0, by0, bx1, by1 = servo_block(q, p)
        J.append((("rect", bx0, by0, bx1, by1), H, top))
        px, py = 11.5 + c, m["h"] / 2 + c                          # body below the tabs, from the CAD
        C.append((("rect", x - px, y - py, x + px, y + py), H, top))
        cz = top + m["cable"]["z"]                                  # the cable leaves the body there
        C.append((("rect", x + px - 0.1, y - SERVO_CABLE_W / 2, bx1 + 0.1, y + SERVO_CABLE_W / 2),
                  H, min(top - 4.0, cz + 3.5)))
        for sx in (-1, 1):
            out["holes"].append((x + sx * SERVO_HOLES[0], y + SERVO_HOLES[1], top, SERVO_HOLE_D))
        out["seat"] = top
    elif code == "MOT" and motor_standing(p):
        t = motor_tower(q, mods, p)
        bx0, by0, bx1, by1 = motor_block(q, p)
        J.append((("rect", bx0, by0, bx1, by1), H, t["top"]))
        C.append((("poly", can_shape(x, y, p, mods)), t["ledge"], t["top"]))
        C.append((("poly", can_shape(x, y, p, mods)), H, t["ledge"] - MOT_LEDGE))
        C.append((("rect", x - 3.0, y - 5.5, x + 3.0, y + 5.5), t["ledge"] - MOT_LEDGE, t["ledge"]))
        # window towards the front (the receiver row), for the cable from the connector
        C.append((("rect", x - 4.0, by0 - 0.1, x + 4.0, y), H, t["ledge"] - MOT_LEDGE))
        out["seat"] = t["ledge"]
    elif code == "MOT":
        m = mods["MOT"]
        face = x + q.get("mx", 0.0) + m["w"] / 2
        cx0, cx1 = face - m["w"], face
        ped = H + MOT_PEDESTAL
        yo = m["can"]["d"] / 2 + c
        J.append((("rect", cx0, y - yo - wall, cx1, y + yo + wall), H, ped))
        zc = ped + m["can"]["flats"] + c
        mid = (cx0 + cx1) / 2
        J.append((("rect", mid - 3.0, y - yo - wall, mid + 3.0, y + yo + wall), ped, zc + 1.6))
        C.append((("rect", mid - 3.1, y - yo, mid + 3.1, y + yo), ped, zc))
        out["seat"] = ped
    elif code == "LH":
        # one pad under the whole hub (from the screw hole to the other end), round at both ends
        m = mods["LH"]
        top = H + HUB_PAD_H
        hx, hy, _ = m["holes"][0]
        a, b = rot(hx, hy, q.get("turn")), rot(-hx, hy, q.get("turn"))
        r = POST_R
        J.append((("circle", x + a[0], y + a[1], r), H, top))
        J.append((("circle", x + b[0], y + b[1], r), H, top))
        J.append((("rect", x + min(a[0], b[0]) - (r if a[0] == b[0] else 0.0), y + min(a[1], b[1]) - (r if a[1] == b[1] else 0.0),
                   x + max(a[0], b[0]) + (r if a[0] == b[0] else 0.0), y + max(a[1], b[1]) + (r if a[1] == b[1] else 0.0)),
                  H, top))
        ox, oy = a
        out["holes"].append((x + ox, y + oy, top, p["ScrewHoleDiameter"]))
        out["seat"] = top
    elif code == "LED":
        # pedestal: the LED lies at the height of the connectors of the mounted LED hub (decided
        # 2026-12-01); a low frame above it, turned by 90 degrees: the gap for the cable faces the front
        seat = H + HUB_PAD_H + HUB_CONN_H
        top = seat + LED_FRAME_H
        J.append((("rect", x0 - LED_WALL, y0 - LED_WALL, x1 + LED_WALL, y1 + LED_WALL), H, top))
        C.append((("rect", x0, y0, x1, y1), seat, top))
        C.append((("rect", x - LED_CABLE_GAP / 2, y0 - LED_WALL - 0.1, x + LED_CABLE_GAP / 2, y0), seat, top))
        out["seat"] = seat
    slots, groove = item_strap(q, p, mods)
    if groove:                     # as on the remote: rounded outer corners, chamfer and fillet in Fusion
        for path in strap_slot_paths(slots, p):
            C.append((("path", path), 0.0, H))
        C.append((("path", strap_groove_path(groove, p)), 0.0, p["StrapDepth"]))
    out["strap"] = (slots, groove)
    return out


SADDLE_ROUND = 1.5      # rounding of the saddle edges (into the cradle and the outer top corners)


def saddle_profile(R, axis, zt, half, H, rf=SADDLE_ROUND, n=8, m=40):
    """Cross-section (y, z) of a saddle of a lying speaker box, centred on y = 0: a block from the
    plate H up to zt with the cradle (circle R around the axis) cut out; the sharp edges where the
    cradle meets the top and the outer top corners are rounded by rf. Counter-clockwise."""
    # fillet circle tangent to the top line (centre rf below it) and outside the cradle circle
    zf = zt - rf
    dy = math.sqrt(max(0.0, (R + rf) ** 2 - (axis - zf) ** 2))
    k = R / (R + rf)                        # tangent point on the cradle, on the line axis -> fillet centre
    t_y, t_z = dy * k, axis + (zf - axis) * k
    a_t = math.atan2(t_z - axis, t_y)       # angle of the tangent point on the cradle (right side)
    right = []
    # outer top right corner, from the side wall up to the top
    right += [(half - rf + rf * math.cos(math.pi / 2 * i / n), zt - rf + rf * math.sin(math.pi / 2 * i / n))
              for i in range(n + 1)]
    # right fillet: from the top line at (dy, zt) down to the cradle tangent point, around (dy, zf)
    a0, a1 = math.pi / 2, math.atan2(t_z - zf, t_y - dy)
    if a1 < a0:
        a1 += 2 * math.pi
    right += [(dy + rf * math.cos(a0 + (a1 - a0) * i / n), zf + rf * math.sin(a0 + (a1 - a0) * i / n))
              for i in range(n + 1)]
    # cradle from the right tangent point down through the bottom to the left one
    b0, b1 = a_t, math.pi - a_t
    if b1 > b0:
        b1 -= 2 * math.pi
    cradle = [(R * math.cos(b0 + (b1 - b0) * i / m), axis + R * math.sin(b0 + (b1 - b0) * i / m))
              for i in range(1, m)]
    left = [(-yy, zz) for yy, zz in reversed(right)]
    return [(-half, H), (half, H)] + right + cradle + left


def rim_inner(poly, p):
    """Inner outline of the rim: the board outline (rectangle with corners rounded by EdgeMargin)
    moved inwards by RimWidth."""
    xs = [a for a, _ in poly]
    ys = [b for _, b in poly]
    r = p["EdgeMargin"]
    ri = r - p["RimWidth"]
    x0, y0, x1, y1 = min(xs) + r, min(ys) + r, max(xs) - r, max(ys) - r
    pts = []
    for cx, cy, a0 in ((x1, y1, 0), (x0, y1, 90), (x0, y0, 180), (x1, y0, 270)):
        for i in range(7):
            a = math.radians(a0 + 15.0 * i)
            pts.append((round(cx + ri * math.cos(a), 4), round(cy + ri * math.sin(a), 4)))
    return pts


TEST_NAMES = {"RX": "Pozice_prijimace", "SRV": "Blok_serva", "MOT": "Drzak_motoru", "DISC": "Kotouc"}
DISC_STEPS = (-0.1, 0.0, 0.1)      # test discs: hole DiscHole + step


def test_pieces(mods, p):
    """Codes of the test pieces printed next to the board (TestPiece)."""
    if not _n(p, "TestPiece"):
        return []
    return ["RX", "SRV", "MOT", "DISC"]


def disc_hole_steps(p):
    return [round(p["DiscHole"] + s, 3) for s in DISC_STEPS]


def disc_marks(k, p):
    """k small bumps (d 1 mm) near the rim opposite the notch: the number of the test disc (1 =
    smallest hole), readable after printing. Returns [(x, y)] around the disc centre."""
    r = p["DiscDiameter"] / 2 - 0.9
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in
            (180.0 + 12.0 * (i - (k - 1) / 2) for i in range(k))]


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
                fw, fh = lw + 2 * LED_WALL, lh + 2 * LED_WALL          # with the frame
                for i in range(int(code[4:])):
                    placed.append({"code": "LED", "label": "LED", "turn": False, "w": lw, "h": lh,
                                   "x": q["x"] - w / 2 + fw / 2 + (i % 2) * (fw + p["LedGap"]),
                                   "y": q["y"] + h / 2 - fh / 2 - (i // 2) * (fh + p["LedGap"])})
                x += ew + gap
                continue
            if code == "MOT" and not motor_standing(p):   # origin = middle of the can, bed also holds shaft and leads
                ex = mods[code]["xy_extent"]
                q["mx"] = -(ex[0] + ex[2]) / 2
            if code == "RX":            # turned by 180 degrees: the power connector (back edge of the
                q["flip"] = True        # XA004) faces the power row, the power cable is short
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
