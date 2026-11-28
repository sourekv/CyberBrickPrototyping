"""Dosah kabelu baterie: delka privodu baterie 14500 z CAD a vzdalenosti od konce baterie
k vypinaci a k vysilacum na vychozi desce (vzdusne i po hrane, X + Y)."""
import json
import math
import sys
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parent.parent
FUS = ROOT / "fusion" / "CyberBrick_Remote"
sys.path.insert(0, str(FUS))
import layout as L  # noqa: E402

mods = json.loads((FUS / "moduly" / "moduly.json").read_text(encoding="utf-8"))
slot = json.loads((FUS / "moduly" / "pozice.json").read_text(encoding="utf-8"))
stl = next((ROOT / "podklady" / "cad").rglob("*Battery-PC003*.stl"))
full_len = float(trimesh.load_mesh(stl).extents[1])
lead = full_len - mods["BAT"]["w"]
print(f"baterie 14500: celkem {full_len:.1f} mm, telo {mods['BAT']['w']:.1f} mm, privod s konektorem {lead:.1f} mm")

p = L.defaults()
placed, _ = L.layout(mods, slot, p)
bat = next(q for q in placed if q["code"] == "BAT")
sw = next(q for q in placed if q["code"] == "SW")
end = (bat["x"] + mods["BAT"]["w"] / 2, bat["y"])                   # wire exits at +x
print(f"konec baterie {end[0]:.1f} / {end[1]:.1f}, vypinac {sw['x']:.1f} / {sw['y']:.1f}")
for edge, dy in (("horni", mods["SW"]["h"] / 2), ("dolni", -mods["SW"]["h"] / 2)):
    c = (sw["x"], sw["y"] + dy)
    print(f"  k {edge} hrane vypinace: vzdusne {math.dist(end, c):.0f} mm, po hranach {abs(c[0]-end[0]) + abs(c[1]-end[1]):.0f} mm")
tx = [q for q in placed if q["code"] == "SLOT" and q["index"] < len(L.PREVIEW) and L.PREVIEW[q["index"]] == "TX"]
for q in tx:
    ox, oy = slot["place"]["TX"]
    c = (q["x"] + ox, q["y"] + oy - mods["TX"]["h"] / 2)                # bottom edge of the transmitter
    for name, a in (("konec baterie", end), ("horni hrana vypinace", (sw["x"], sw["y"] + mods["SW"]["h"] / 2))):
        print(f"vysilac {c[0]:+.0f}: od {name}: vzdusne {math.dist(a, c):.0f} mm, po hranach {abs(c[0]-a[0]) + abs(c[1]-a[1]):.0f} mm")
