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
  - power switch XA007: the same tray as on the remote (decided 2026-12-01), a block as high as
    the remote board (TrayHeight) with the switch bed of the remote cut into it (recess, rounded
    cavity, screw hole: cb_fusion.switch_beds is reused as it is);
  - battery 14500 / 3x AAA box: the same tray as on the remote (decided 2026-12-01), a block on the
    plate as high as the remote board (TrayHeight) with the bed of the remote cut into it
    (cradle of the pack cross-section or the plain bed of the box, strap slots, groove on the bottom,
    chamfer, fillet: cb_fusion.battery_beds is reused as it is);
  - speaker box: always standing (the lying variant was dropped 2026-12-01) in a ring
    (SpeakerRingHeight), no strap;
  - servo 9g: a block with a pocket for the body, the tabs lie on its top (no screw holes), the
    slot for the cable open from the top down to the plate (decided 2026-12-01);
  - motor 030 standing: a tower, the can on a ledge, the end bell and the connector below it, a
    window at the bottom for the cable, the disc on the shaft above (always standing: the lying
    variant was dropped 2026-12-01);
  - LED hub XA006: two pads with the screw hole; LED KB003: a low frame with a gap for the cable.

Rows front (near the user) to back:
  1. power: up to two batteries (Battery, Battery2), each a 14500 with its own switch XA007 or a
     3x AAA box (2026-12-02);
  2. receivers: 1 or 2 (Receivers, one for each transmitter; 2026-12-02), each in its own row (RX,
     turned by 180 degrees: its power connector faces the power row); up to two sound modules
     (SoundModules, 0 = none), each next to its own receiver: the shield of the sound module (SND)
     and the speaker box (BOX) to the right;
  3. motors 030 (Motors), LED hubs (LedHubs) each with its LEDs (LedsPerHub);
  4. servos 9g (Servos): a receiver has S1..S4, a sound module takes S4 of its receiver, so 4 per
     receiver without and 3 with a sound module, at most 6 on the board (2026-12-02); one row of
     servos per receiver, the servos shared out evenly.
Each row is centred; the board is the bounding rectangle grown by EdgeMargin.

What to edit here: PARAMS (defaults of a new design).
"""
import json
import math
from pathlib import Path

from cb_geometry import *                     # noqa: F401,F403
from cb_geometry import BATTERY_CODES, bed_size, defaults_of, dialog_groups_of

PARAMS = {        # name: (default, unit, comment)
    "Receivers": (1, "", "Pocet prijimacu, jeden na kazdy vysilac (1 nebo 2)"),
    "SoundModules": (1, "", "Pocet zvukovych modulu (0 az 2, nejvys jeden na prijimac), kazdy vedle sveho prijimace (0 = bez zvukoveho modulu a ozvucnice)"),
    "SpeakerBox": (30, "ml", "Ozvucnice: 30 nebo 15 ml, 0 = jen reproduktor bez ozvucnice"),
    "Battery": (1, "", "Napajeni, prvni baterie: 0 = zadna (z USB), 1 = 14500 7,4 V PC003 s vlastnim vypinacem XA007, 2 = box 3x AAA XA012"),
    "Battery2": (0, "", "Druha baterie: 0 = zadna, 1 = 14500 s vlastnim vypinacem XA007, 2 = box 3x AAA"),
    "Servos": (3, "", "Pocet serv 9g, 1 az 6: prijimac bere 4 serva, se zvukovym modulem 3 (S4 bere zvukovy modul); rada serv pro kazdy prijimac"),
    "Motors": (2, "", "Pocet motoru 030 v drzacich (M1, M2)"),
    "LedHubs": (2, "", "Pocet LED hubu XA006"),
    "LedsPerHub": (1, "", "Pocet RGBW LED KB003 u kazdeho hubu (1 az 4)"),
    "MotorBlockHeight": (31.0, "mm", "Vyska veze motoru nastojato nad deskou: pod plechovkou je zadni vicko a konektor (10,7 mm) a rimsa 2 mm, plechovka 18,6 mm"),
    "DiscDiameter": (24.0, "mm", "Kotouc na hrideli motoru: prumer"),
    "DiscThickness": (1.2, "mm", "Kotouc: tloustka"),
    "DiscHubDiameter": (4.5, "mm", "Kotouc: prumer naboje"),
    "DiscHubLength": (6.0, "mm", "Kotouc: delka naboje pod kotoucem; s mezerou 1 mm nad celem motoru konci kotouc u konce hridele (8,4 mm)"),
    "DiscHole": (1.4, "mm", "Kotouc: dira na hridel 1,5 mm (nalisovani; doladit zkusebnimi kotouci DiscHoleTest)"),
    "DiscHoleTest": (0, "", "Zkusebni kotouce pro vyrobni toleranci: 1 = navic tri kotouce s dirou DiscHole - krok / DiscHole / + krok, oznacene 1 / 2 / 3 vystupky u okraje"),
    "DiscHoleStep": (0.1, "mm", "Krok diry zkusebnich kotoucu (DiscHoleTest)"),
    "DiscArms": (3, "", "Kotouc: pocet spiralovych prorezu (smer otaceni)"),
    "DiscSlot": (1.6, "mm", "Kotouc: sirka spiraloveho prorezu"),
    "DiscMark": (1, "", "Kotouc: 1 = jeden zarez na obvodu jako znacka pro mereni otacek"),
    "LedGap": (3.0, "mm", "Mezera mezi rameckami LED jednoho hubu (mrizka az 2 x 2)"),
    "ServoHorn": (1, "", "Paka serva v ukazce osazeni: 0 = zadna, 1 = rovna, 2 = krizova, 3 = jednostranna (site z CAD od Bambu)"),
    "ServoBlockHeight": (17.0, "mm", "Vyska bloku serva nad deskou: telo serva pod uchyty ma 16,3 mm"),
    "HolderWall": (2.4, "mm", "Stena drzaku (blok serva, vez motoru, vanicka baterie, prstenec ozvucnice)"),
    "SpeakerRingHeight": (11.0, "mm", "Vyska prstence ozvucnice nad deskou (ozvucnice v nem stoji, reproduktor nahoru)"),
    "TrayHeight": (10.0, "mm", "Vanicky baterie a vypinace: vyska od spodku desky, stejna jako deska ovladace (luzka jsou stejna jako na ovladaci)"),
    "FloorThickness": (1.2, "mm", "Vanicky: nejmensi tloustka dna pod dutinou vypinace a nad drazkou pro pasek (jako na ovladaci)"),
    "PcbRecess": (1.6, "mm", "Vanicka vypinace: hloubka luzka pro desku vypinace (jako na ovladaci)"),
    "CavityMargin": (0.6, "mm", "Vanicka vypinace: rezerva pod vyvody v dutine (jako na ovladaci)"),
    "BedRound": (3.0, "mm", "Vanicka vypinace: zaobleni rohu luzka, u rohu desky vypinace mensi (jako na ovladaci)"),
    "Strap": (1, "", "1 = pasek se suchym zipem pres baterii: dva otvory ve vanicce vedle luzka a drazka zespodu (jako na ovladaci)"),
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
    "TestPiece": (1, "", "Zkusebni dily vedle desky: 0 = zadne, 1 = pozice prijimace, blok serva a drzak motoru (kotouce motoru jsou vzdy, jeden na kazdy motor)"),
}

DIALOG_LABELS = {
    "Receivers": "Přijímače (vysílače)", "SoundModules": "Zvukové moduly", "SpeakerBox": "Ozvučnice",
    "Battery": "Baterie 1", "Battery2": "Baterie 2", "Servos": "Serva", "Motors": "Motory 030", "LedHubs": "LED huby",
    "LedsPerHub": "LED u hubu", "ServoBlockHeight": "Výška bloku serva", "ServoHorn": "Páka serva (ukázka)", "HolderWall": "Stěna držáků",
    "SpeakerRingHeight": "Výška prstence ozvučnice", "TrayHeight": "Výška vaniček baterie a vypínače",
    "FloorThickness": "Dno vaniček", "PcbRecess": "Hloubka lůžka vypínače",
    "CavityMargin": "Rezerva v dutině vypínače", "BedRound": "Zaoblení rohů lůžka vypínače",
    "Strap": "Pásek přes baterii a ozvučnici", "StrapWidth": "Šířka pásku", "StrapSlot": "Šířka otvoru pro pásek",
    "StrapDepth": "Hloubka drážky pro pásek", "BatteryChamfer": "Zkosení otvorů pro pásek",
    "StrapRound": "Zaoblení hrany pro pásek",
    "MotorBlockHeight": "Výška věže motoru", "DiscDiameter": "Průměr kotouče", "DiscThickness": "Tloušťka kotouče",
    "DiscHubDiameter": "Průměr náboje kotouče", "DiscHubLength": "Délka náboje kotouče",
    "DiscHole": "Díra kotouče na hřídel", "DiscHoleTest": "Zkušební kotouče (tolerance díry)",
    "DiscHoleStep": "Krok díry zkušebních kotoučů", "DiscArms": "Spirálové průřezy kotouče", "DiscSlot": "Šířka průřezu",
    "DiscMark": "Zářez na obvodu kotouče", "LedGap": "Mezera mezi LED", "ShowModules": "Ukázka osazení",
    "TestPiece": "Zkušební díly", "BoardThickness": "Tloušťka desky", "RimHeight": "Výška okraje desky",
    "RimWidth": "Šířka okraje desky", "Clearance": "Vůle kolem desek",
    "ScrewHoleDiameter": "Díra pro šroub M2,5", "ScrewHoleDepth": "Hloubka díry pro šroub",
    "ModuleGap": "Mezera mezi držáky", "RowGap": "Mezera mezi řadami", "EdgeMargin": "Okraj desky",
    "EdgeChamfer": "Zkosení obvodu desky",
}
DIALOG_CHOICES = {
    "Battery": ["žádná (USB)", "14500 7,4 V s vypínačem", "box 3x AAA (vypínač vestavěný)"],
    "Battery2": ["žádná", "14500 7,4 V s vypínačem", "box 3x AAA (vypínač vestavěný)"],
    "ShowModules": ["ne, jen deska", "zjednodušené meshe"],
    "TestPiece": ["žádné", "přijímač, servo a motor"],
    "ServoHorn": ["žádná", "rovná", "křížová", "jednostranná"],
    "SpeakerBox": ["žádná (jen reproduktor)", "15 ml", "30 ml"],
}
# English texts of the settings window (used when Fusion runs in another language than Czech)
DIALOG_LABELS_EN = {
    "Receivers": "Receivers (transmitters)", "SoundModules": "Sound modules", "SpeakerBox": "Speaker box",
    "Battery": "Battery 1", "Battery2": "Battery 2", "Servos": "Servos", "Motors": "030 motors", "LedHubs": "LED hubs",
    "LedsPerHub": "LEDs per hub", "ServoBlockHeight": "Servo block height", "ServoHorn": "Servo horn (sample)",
    "HolderWall": "Holder wall",
    "SpeakerRingHeight": "Speaker ring height", "TrayHeight": "Battery and switch tray height",
    "FloorThickness": "Tray floor", "PcbRecess": "Switch bed depth",
    "CavityMargin": "Margin in the switch cavity", "BedRound": "Switch bed corner rounding",
    "Strap": "Strap over the battery", "StrapWidth": "Strap width", "StrapSlot": "Strap slot width",
    "StrapDepth": "Strap groove depth", "BatteryChamfer": "Strap slot chamfer",
    "StrapRound": "Strap edge rounding",
    "MotorBlockHeight": "Motor tower height", "DiscDiameter": "Disc diameter", "DiscThickness": "Disc thickness",
    "DiscHubDiameter": "Disc hub diameter", "DiscHubLength": "Disc hub length",
    "DiscHole": "Disc shaft hole", "DiscHoleTest": "Test discs (hole tolerance)",
    "DiscHoleStep": "Test disc hole step", "DiscArms": "Disc spiral slots", "DiscSlot": "Slot width",
    "DiscMark": "Notch on the disc rim", "LedGap": "Gap between LEDs", "ShowModules": "Sample fitting",
    "TestPiece": "Test pieces", "BoardThickness": "Board thickness", "RimHeight": "Board rim height",
    "RimWidth": "Board rim width", "Clearance": "Clearance around PCBs",
    "ScrewHoleDiameter": "Hole for M2.5 screw", "ScrewHoleDepth": "Screw hole depth",
    "ModuleGap": "Gap between holders", "RowGap": "Gap between rows", "EdgeMargin": "Board margin",
    "EdgeChamfer": "Board edge chamfer",
}
DIALOG_CHOICES_EN = {
    "Battery": ["none (USB)", "14500 7.4 V with switch", "3x AAA box (built-in switch)"],
    "Battery2": ["none", "14500 7.4 V with switch", "3x AAA box (built-in switch)"],
    "ShowModules": ["no, board only", "simplified meshes"],
    "TestPiece": ["none", "receiver, servo and motor"],
    "ServoHorn": ["none", "straight", "cross", "single-sided"],
    "SpeakerBox": ["none (speaker only)", "15 ml", "30 ml"],
}
DIALOG_GROUPS_EN = {"Sestava": "Assembly", "Výroba (podle zkušebního tisku)": "Manufacturing (from the test print)",
                    "Rozměry a tvar (měnit jen výjimečně)": "Dimensions and shape (change only rarely)"}
DIALOG_CHOICE_VALUES = {"SpeakerBox": [0, 15, 30]}     # the items stand for these values, not 0, 1, 2
DIALOG_CHECKS = ["Strap", "DiscMark", "DiscHoleTest"]
DIALOG_LIMITS = {"Receivers": (1, 2), "SoundModules": (0, 2), "Servos": (1, 6), "Motors": (0, 2), "LedHubs": (0, 4),
                 "LedsPerHub": (1, 4), "DiscArms": (0, 6)}
DIALOG_GROUPS = [
    ("Sestava", True, ["Receivers", "SoundModules", "SpeakerBox", "Battery", "Battery2", "Servos", "Motors",
                       "LedHubs", "LedsPerHub", "ShowModules", "ServoHorn", "TestPiece"]),
    ("Výroba (podle zkušebního tisku)", False, ["ScrewHoleDiameter", "Clearance", "StrapWidth", "StrapSlot",
                                                "StrapDepth", "BatteryChamfer", "StrapRound", "EdgeChamfer",
                                                "DiscHole", "DiscHoleTest", "DiscHoleStep"]),
    ("Rozměry a tvar (měnit jen výjimečně)", False, []),
]


def dialog_limits(vals):
    """Limits that depend on other values: a sound module only next to a receiver, the servos the
    receivers can take (servo_slots). The window moves a value outside back (the spinner itself keeps
    DIALOG_LIMITS)."""
    r = receivers(dict(vals, SoundModules=0))
    return {"SoundModules": (0, r), "Servos": (1, min(MAX_SERVOS, sum(servo_slots(vals))))}


def dialog_groups():
    return dialog_groups_of(DIALOG_GROUPS, PARAMS)


def defaults():
    return defaults_of(PARAMS)


SOUND_DIR = Path(__file__).resolve().parent.parent.parent / "resources" / "sound"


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
        # relative to fusion/common/modules like the other preview meshes
        "preview": "../../../resources/sound/shield.stl"}}
    box = json.loads((Path(sound_dir) / "speaker_box.json").read_text(encoding="utf-8"))
    for ml, b in box["boxes_ml"].items():
        mods[f"BOX{ml}"] = {"label": f"Ozvucnice {ml} ml", "kind": "speaker", "d": b["outer_d"],
                            "thread_d": b["thread_d"], "cap_d": box["cap"]["d"], "len": b["with_cap_h"],
                            "body_len": b["total_h"],
                            "w": box["cap"]["d"], "h": box["cap"]["d"], "below": 0.0, "above": b["with_cap_h"],
                            "holes": [],
                            # meshes of the box (standing on its bottom, cable hole at +x) and of the cap
                            # (printed top down) from CyberBrickSound; the cap goes on turned over, its
                            # top plate at cap_top_z above the bottom of the box (as speaker_box.scad)
                            "preview": f"../../../resources/sound/speaker_box_{ml}ml.stl",
                            "cap_preview": "../../../resources/sound/speaker_box_cap.stl",
                            "cap_top_z": round(b["total_h"] + box["scad_values"]["rim_proud"]
                                               + box["scad_values"]["cap_top"], 3)}
    return mods


def _n(p, k):
    return max(0, int(round(p.get(k, 0))))


MAX_SERVOS = 6              # on the whole board (2026-12-02)


def servo_slots(p):
    """Servos each receiver can take: S1..S4, a sound module takes S4 of its receiver, so 4 without
    and 3 with a sound module (the sound modules sit next to the first receivers)."""
    return [3 if i < sound_modules(p) else 4 for i in range(receivers(p))]


def servo_count(p):
    """Servos on the board: 1 to what the receivers can take, at most 6."""
    return max(1, min(MAX_SERVOS, sum(servo_slots(p)), _n(p, "Servos")))


def servo_split(p):
    """Servos of each receiver: the servos shared out evenly, each receiver within its slots."""
    slots = servo_slots(p)
    out = [0] * len(slots)
    n = servo_count(p)
    while n > 0:
        i = min((k for k in range(len(slots)) if out[k] < slots[k]), key=lambda k: out[k])
        out[i] += 1
        n -= 1
    return out


def receivers(p):
    """Number of receivers, 1 or 2 (one for each transmitter), at least one for each sound module."""
    return max(1, min(2, max(_n(p, "Receivers") if "Receivers" in p else 1, sound_modules(p))))


def sound_modules(p):
    """Number of sound modules, 0 to 2."""
    return min(2, _n(p, "SoundModules"))


def batteries(p):
    """Battery codes of the power row, up to two (Battery, Battery2): "BAT" (14500, each with its own
    switch) or "AAA"."""
    return [c for c in (BATTERY_CODES.get(_n(p, "Battery")), BATTERY_CODES.get(_n(p, "Battery2"))) if c]


def item_size(code, mods, p, turn=False):
    """(w, h) of the bed of an item (the part with its clearance), in the board frame."""
    c = p["Clearance"]
    if code.startswith("LEDG"):              # the LEDs of one hub: a grid of up to 2 x 2
        n = int(code[4:])
        w, h = bed_size(mods["LED"], p)
        w, h = w + 2 * led_wall(p), h + 2 * led_wall(p)
        cols, rws = min(n, 2), (n + 1) // 2
        return cols * w + (cols - 1) * p["LedGap"], rws * h + (rws - 1) * p["LedGap"]
    m = mods[code]
    if code.startswith("BOX"):              # standing: the ring around the cap
        w = h = m["cap_d"] + 2 * c
    elif code == "SRV":
        w, h = m["tab"]["span"] + 2 * c, m["h"] + 2 * c
    elif code == "MOT":     # always standing (the lying variant was dropped 2026-12-01): pocket for the can, shaft up
        w, h = m["can"]["d"] + 2 * c, m["can"]["flats"] + 2 * c
    else:
        w, h = bed_size(m, p)
    return (h, w) if turn else (w, h)


STRAPPED = ("BAT", "AAA")      # held by the velcro strap (the speaker box stands in its ring)


def strapped(code, p):
    """The item is held by the velcro strap: only the battery."""
    return strap_on(p) and code in STRAPPED
PCB_CODES = ("RX", "SND")
POST_R = 2.8            # posts with a screw hole
SEAT_MARGIN = 0.5       # free space under the lowest part of a PCB
SERVO_CABLE_W = 5.0     # window for the servo cable in the block wall
MOT_REAR = 10.7         # end bell and connector below the can of a standing motor
MOT_LEDGE = 2.0         # ledge carrying the can
def led_wall(p):
    """Wall of the frame around an LED: as thick as the other holders (HolderWall, was 1.2 mm),
    so the outer corners take the same radius as the battery tray (2026-12-02)."""
    return p["HolderWall"]
LED_FRAME_H = 2.0
LED_CABLE_GAP = 3.0     # gap in the LED frame for the IDC cable
HUB_PAD_H = 2.0         # pads under the LED hub
HUB_CONN_H = 3.5        # top of the IDC connectors of the LED hub above its PCB bottom (from the CAD)


def envelope_pad(code, p, mods):
    """(x, y) the item takes beyond its bed: walls, the disc of a motor, the strap slots."""
    wall = p["HolderWall"]
    strap = p["StrapSlot"] if strapped(code, p) else 0.0
    if code in ("SRV", "SW"):
        return wall, wall
    if code == "MOT":
        c = p["Clearance"]
        can = mods["MOT"]["can"]
        half = p["DiscDiameter"] / 2 + 1.0           # the disc needs 1 mm free around it
        return (max(wall, half - (can["d"] / 2 + c)), max(wall, half - (can["flats"] / 2 + c)))
    if code in ("BAT", "AAA"):              # the tray: wall around the bed and the strap slots
        return wall, wall + strap
    if strapped(code, p):
        return 0.0, strap
    return 0.0, 0.0


def item_strap(q, p, mods=None):
    """Velcro strap across the battery (along Y), exactly as on the remote: two slots next to the
    bed and the groove on the bottom joining them. Returns (slots, groove) or ([], None)."""
    if not strapped(q["code"], p) or not mods:
        return [], None
    return strap_rects(q, mods, p)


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


def rot(dx, dy, turn):
    """Offset in the module frame to the board frame (turned by 90 degrees as the preview mesh)."""
    return (dy, -dx) if turn else (dx, dy)


def tray_path(rect, r):
    """Rectangle with all corners rounded by r as a path for Sk.path (trays, servo blocks, motor
    towers, LED frames)."""
    x0, y0, x1, y1 = rect
    r = max(0.0, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01))
    if r < 0.1:
        return [("line", (x0, y0), (x1, y0)), ("line", (x1, y0), (x1, y1)),
                ("line", (x1, y1), (x0, y1)), ("line", (x0, y1), (x0, y0))]
    k = r * (1 - math.sqrt(0.5))
    return [("line", (x0 + r, y0), (x1 - r, y0)), ("arc", (x1 - r, y0), (x1 - k, y0 + k), (x1, y0 + r)),
            ("line", (x1, y0 + r), (x1, y1 - r)), ("arc", (x1, y1 - r), (x1 - k, y1 - k), (x1 - r, y1)),
            ("line", (x1 - r, y1), (x0 + r, y1)), ("arc", (x0 + r, y1), (x0 + k, y1 - k), (x0, y1 - r)),
            ("line", (x0, y1 - r), (x0, y0 + r)), ("arc", (x0, y0 + r), (x0 + k, y0 + k), (x0 + r, y0))]


def holders(q, mods, p):
    """Everything printed for one placed item, standing on the plate (Z = BoardThickness):
    {"join": [(shape, z0, z1[, sketch tag])], "cut": [(shape, z0, z1)], "holes": [(x, y, z_top, d)],
     "seat": z of the part}; trays of the remote: "battery" / "switch" = top of the tray (the beds
    are cut by cb_fusion.battery_beds / switch_beds), "battery_strap": (slots, groove) for the preview.
    shape = ("rect", x0, y0, x1, y1) | ("circle", x, y, r) | ("poly", [(x, y)]) | ("path", segs of
    cb_geometry.bed_path). The cuts only open pockets inside the holder's own joins."""
    code = q["code"]
    H = p["BoardThickness"]
    c = p["Clearance"]
    wall = p["HolderWall"]
    x, y, w, h = q["x"], q["y"], q["w"], q["h"]
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    out = {"join": [], "cut": [], "holes": [], "seat": H}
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
        xo = max(abs(hx) for hx, _ in holes) + POST_R     # outer edge in line with the posts (no step)
        yb = max(abs(hy) for _, hy in holes)
        for s in (-1, 1):
            J.append((("rect", x + min(s * xi, s * xo), y - yb, x + max(s * xi, s * xo), y + yb),
                      H, seat))
        out["seat"] = seat
    elif code == "SW":
        # the tray of the remote: a block as high as the remote board, the recess, cavity and screw
        # hole are cut by cb_fusion.switch_beds (out["switch"] = top of the tray)
        # shaped like the battery tray (2026-12-02): corners rounded by the wall, the top outer edge
        # chamfered by EdgeChamfer, the bed edges inside sharp
        top = max(H, p["TrayHeight"])
        out["tray"] = (("path", tray_path((x0 - wall, y0 - wall, x1 + wall, y1 + wall), wall)), H, top)
        out["switch"] = top
        out["seat"] = top - p["PcbRecess"]
    elif code in ("BAT", "AAA"):
        # the tray of the remote: a block as high as the remote board, the bed, slots, groove,
        # chamfer and fillet are cut by cb_fusion.battery_beds (out["battery"] = top of the tray).
        # Shaped like the battery test piece of the remote (2026-12-02): outer corners rounded by
        # the wall (radius = margin there), the top outer edge chamfered by EdgeChamfer; the block is
        # built on its own (out["tray"]) and joined to the board after the chamfer
        top = max(H, p["TrayHeight"])
        s = p["StrapSlot"] if strapped(code, p) else 0.0
        out["tray"] = (("path", tray_path((x0 - wall, y0 - s - wall, x1 + wall, y1 + s + wall), wall)), H, top)
        out["battery"] = top
        out["seat"] = battery_floor(p)
    elif code.startswith("BOX"):
        m = mods[code]
        r_in = m["d"] / 2 + c
        top = H + p["SpeakerRingHeight"]          # 11 mm (5 mm higher than before, 2026-12-01)
        # a block of its own with the top outer edge chamfered like the trays (2026-12-02), the
        # opening cut after that keeps a sharp inner edge
        out["tray"] = (("circle", x, y, r_in + wall), H, top)
        C.append((("circle", x, y, r_in), H, top))
    elif code == "SRV":
        m = mods["SRV"]
        top = H + p["ServoBlockHeight"]
        bx0, by0, bx1, by1 = servo_block(q, p)
        # outer vertical edges rounded by the wall like the battery tray (2026-12-02)
        J.append((("path", tray_path((bx0, by0, bx1, by1), wall)), H, top))
        px, py = 11.5 + c, m["h"] / 2 + c                          # body below the tabs, from the CAD
        C.append((("rect", x - px, y - py, x + px, y + py), H, top))
        # slot for the cable through the end wall, open from the top down to the plate: the servo
        # goes in with its cable from above (decided 2026-12-01, no screw holes for the tabs)
        C.append((("rect", x + px - 0.1, y - SERVO_CABLE_W / 2, bx1 + 0.1, y + SERVO_CABLE_W / 2), H, top))
        out["seat"] = top
    elif code == "MOT":
        t = motor_tower(q, mods, p)
        bx0, by0, bx1, by1 = motor_block(q, p)
        J.append((("path", tray_path((bx0, by0, bx1, by1), wall)), H, t["top"]))   # rounded like the battery tray
        C.append((("poly", can_shape(x, y, p, mods)), t["ledge"], t["top"]))
        C.append((("poly", can_shape(x, y, p, mods)), H, t["ledge"] - MOT_LEDGE))
        C.append((("rect", x - 3.0, y - 5.5, x + 3.0, y + 5.5), t["ledge"] - MOT_LEDGE, t["ledge"]))
        # window towards the front (the receiver row), for the cable from the connector
        C.append((("rect", x - 4.0, by0 - 0.1, x + 4.0, y), H, t["ledge"] - MOT_LEDGE))
        out["seat"] = t["ledge"]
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
        J.append((("path", tray_path((x0 - led_wall(p), y0 - led_wall(p), x1 + led_wall(p), y1 + led_wall(p)), led_wall(p))),
                  H, top))                                  # rounded like the battery tray
        C.append((("rect", x0, y0, x1, y1), seat, top))
        C.append((("rect", x - LED_CABLE_GAP / 2, y0 - led_wall(p) - 0.1, x + LED_CABLE_GAP / 2, y0), seat, top))
        out["seat"] = seat
    if "battery" in out:
        out["battery_strap"] = item_strap(q, p, mods)
    return out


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


TEST_NAMES = {"RX": "Pozice_prijimace", "SRV": "Blok_serva", "MOT": "Drzak_motoru"}


def test_pieces(mods, p):
    """Codes of the test pieces printed next to the board (TestPiece)."""
    if not _n(p, "TestPiece"):
        return []
    return ["RX", "SRV", "MOT"]


def disc_hole_steps(p):
    """Holes of the test discs (DiscHoleTest): DiscHole - step, DiscHole, DiscHole + step."""
    s = p["DiscHoleStep"]
    return [round(p["DiscHole"] + k * s, 3) for k in (-1, 0, 1)]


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
    r = []
    for i, bat in enumerate(batteries(p)):     # each 14500 with its own switch next to it
        if bat == "BAT":
            r += [("BAT", f"baterie 14500 {i + 1}", False), ("SW", f"vypinac {i + 1}", False)]
        else:
            r.append(("AAA", f"box 3x AAA {i + 1}", False))
    if r:
        out.append(r)
    box = f"BOX{_n(p, 'SpeakerBox')}" if _n(p, "SpeakerBox") else None
    for i in range(receivers(p)):
        r = [("RX", f"prijimac {i + 1}", False)]
        if i < sound_modules(p):               # the speaker box only with a sound module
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
    split = servo_split(p)                     # one row of servos per receiver
    for rx, k in enumerate(split, 1):
        if k:
            out.append([("SRV", f"S{i + 1}" + (f" (prijimac {rx})" if len(split) > 1 else ""), False)
                        for i in range(k)])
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
                fw, fh = lw + 2 * led_wall(p), lh + 2 * led_wall(p)          # with the frame
                for i in range(int(code[4:])):
                    placed.append({"code": "LED", "label": "LED", "turn": False, "w": lw, "h": lh,
                                   "x": q["x"] - w / 2 + fw / 2 + (i % 2) * (fw + p["LedGap"]),
                                   "y": q["y"] + h / 2 - fh / 2 - (i // 2) * (fh + p["LedGap"])})
                x += ew + gap
                continue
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
