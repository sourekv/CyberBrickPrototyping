"""Layout of the sound module test platform - pure Python (no Fusion API), shared by the Fusion
script CyberBrick_SoundTest.py (to come) and by the scripts in scripts/ (preview_layout.py sound).
The geometry shared with the other products is in fusion/common/cb_geometry.py.

Board frame (mm): X = right, Y = away from the user, Z = up, bottom of the board Z = 0.

The platform is built in rows, front (near the user) to back:
  1. power: battery 14500 with the switch XA007, or the 3x AAA box (Battery);
  2. sound: per sound module (SoundModules) its receiver XA003 + XA004 (RX) and the shield of the
     sound module (SND) side by side on the same kind of bed ("receiver position", the boards have
     the same outline and holes), the speaker box (BOX) to the right of the shield;
  3. motors 030 (Motors) lying in holders, LED hubs (LedHubs) each with its RGB LEDs (LedsPerHub);
  4. servos 9g (Servos) standing, shaft up, tabs on the top face. With a sound module on S4 only
     S1..S3 of each receiver are free, so at most 3 x SoundModules servos are placed.
Each row is centred; the board is the bounding rectangle grown by EdgeMargin.

What to edit here: PARAMS (defaults of a new design).
"""
import json
from pathlib import Path

from cb_geometry import *                     # noqa: F401,F403
from cb_geometry import BATTERY_CODES, bed_size, defaults_of, dialog_groups_of

PARAMS = {        # name: (default, unit, comment)
    "SoundModules": (1, "", "Pocet zvukovych modulu, kazdy s vlastnim prijimacem"),
    "SpeakerBox": (30, "ml", "Ozvucnice: 30 nebo 15 ml, 0 = jen reproduktor bez ozvucnice"),
    "SpeakerLying": (0, "", "Ozvucnice: 0 = stoji (reproduktor nahoru), 1 = lezi v kolebce"),
    "Battery": (1, "", "Napajeni: 0 = zadne (z USB), 1 = 14500 7,4 V PC003 s vypinacem XA007, 2 = box 3x AAA XA012"),
    "Servos": (4, "", "Pocet serv 9g (S4 kazdeho prijimace bere zvukovy modul, vejde se jich nejvys 3 x SoundModules)"),
    "Motors": (2, "", "Pocet motoru 030 v drzacich (M1, M2)"),
    "LedHubs": (2, "", "Pocet LED hubu XA006"),
    "LedsPerHub": (1, "", "Pocet RGBW LED KB003 u kazdeho hubu"),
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
    "TestPiece": (1, "", "Zkusebni dily vedle desky: 0 = zadne, 1 = pozice prijimace a ozvucnice"),
}

DIALOG_LABELS = {
    "SoundModules": "Zvukové moduly", "SpeakerBox": "Ozvučnice", "SpeakerLying": "Ozvučnice leží",
    "Battery": "Napájení", "Servos": "Serva", "Motors": "Motory 030", "LedHubs": "LED huby",
    "LedsPerHub": "LED u hubu", "ShowModules": "Ukázka osazení", "TestPiece": "Zkušební díly",
    "BoardThickness": "Tloušťka desky", "FloorThickness": "Nejmenší tloušťka dna",
    "CableGap": "Mezera pro kabel pod moduly", "Clearance": "Vůle kolem desek",
    "BedRound": "Zaoblení rohů lůžek", "ScrewHoleDiameter": "Díra pro šroub M2,5",
    "ScrewHoleDepth": "Hloubka díry pro šroub", "ModuleGap": "Mezera mezi lůžky",
    "RowGap": "Mezera mezi řadami", "EdgeMargin": "Okraj desky", "EdgeChamfer": "Zkosení obvodu desky",
}
DIALOG_CHOICES = {
    "Battery": ["žádné (USB)", "14500 7,4 V s vypínačem", "box 3x AAA (vypínač vestavěný)"],
    "ShowModules": ["ne, jen deska", "zjednodušené meshe"],
    "TestPiece": ["žádné", "pozice přijímače a ozvučnice"],
}
DIALOG_CHECKS = ["SpeakerLying"]
DIALOG_LIMITS = {"SoundModules": (0, 3), "Servos": (0, 4), "Motors": (0, 2), "LedHubs": (0, 4),
                 "LedsPerHub": (0, 4)}
DIALOG_GROUPS = [
    ("Sestava", True, ["SoundModules", "SpeakerBox", "SpeakerLying", "Battery", "Servos", "Motors",
                       "LedHubs", "LedsPerHub", "ShowModules", "TestPiece"]),
    ("Výroba (podle zkušebního tisku)", False, ["ScrewHoleDiameter", "Clearance", "EdgeChamfer", "BedRound"]),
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
    """Servos that can be connected: each receiver has S1..S4 and S4 is taken by its sound module."""
    return min(_n(p, "Servos"), 3 * _n(p, "SoundModules"))


def item_size(code, mods, p, turn=False):
    """(w, h) of the bed of an item, in the board frame."""
    c = p["Clearance"]
    m = mods[code]
    if code.startswith("BOX"):
        if int(round(p.get("SpeakerLying", 0))):
            w, h = m["len"] + 2 * c, m["cap_d"] + 2 * c
        else:
            w = h = m["cap_d"] + 2 * c
    elif code == "SRV":
        w, h = m["tab"]["span"] + 2 * c, m["h"] + 2 * c
    elif code == "MOT":
        x0, _, x1, _ = m["xy_extent"]
        w, h = x1 - x0 + 2 * c, m["h"] + 2 * c
    else:
        w, h = bed_size(m, p)
    return (h, w) if turn else (w, h)


def rows(mods, p):
    """Rows front to back, each a list of [(code, label, turn)]."""
    out = []
    bat = BATTERY_CODES.get(_n(p, "Battery"))
    if bat == "BAT":
        out.append([("BAT", "baterie 14500", False), ("SW", "vypinac", False)])
    elif bat == "AAA":
        out.append([("AAA", "box 3x AAA", False)])
    box = f"BOX{_n(p, 'SpeakerBox')}" if _n(p, "SpeakerBox") else None
    for i in range(_n(p, "SoundModules")):
        r = [("RX", f"prijimac {i + 1}", False), ("SND", f"zvukovy modul {i + 1}", False)]
        if box and box in mods:
            r.append((box, f"ozvucnice {_n(p, 'SpeakerBox')} ml", False))
        out.append(r)
    r = [("MOT", f"M{i + 1}", False) for i in range(_n(p, "Motors"))]
    for i in range(_n(p, "LedHubs")):
        r.append(("LH", f"LED hub {i + 1}", True))
        r += [("LED", "LED", False)] * _n(p, "LedsPerHub")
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
        width = sum(w for w, _ in sizes) + gap * (len(r) - 1)
        rh = max(h for _, h in sizes)
        x = -width / 2
        for (code, label, turn), (w, h) in zip(r, sizes):
            q = {"code": code, "label": label, "x": x + w / 2, "y": y + rh / 2, "w": w, "h": h, "turn": turn}
            if code == "MOT":        # module origin = middle of the can, the bed also holds shaft and leads
                ex = mods[code]["xy_extent"]
                q["mx"] = -(ex[0] + ex[2]) / 2
            placed.append(q)
            x += w + gap
        y += rh + rgap
    if not placed:
        raise ValueError("Neni co rozmistit - vsechny pocty jsou 0.")
    x0 = min(q["x"] - q["w"] / 2 for q in placed)
    x1 = max(q["x"] + q["w"] / 2 for q in placed)
    y0 = min(q["y"] - q["h"] / 2 for q in placed)
    y1 = max(q["y"] + q["h"] / 2 for q in placed)
    dx, dy = -(x0 + x1) / 2, -(y0 + y1) / 2
    for q in placed:
        q["x"] += dx
        q["y"] += dy
    rect = {"code": "_", "x": 0.0, "y": 0.0}
    m = {"_": {"w": x1 - x0 - 2 * p["Clearance"], "h": y1 - y0 - 2 * p["Clearance"]}}
    return placed, outline([rect], m, None, p)
