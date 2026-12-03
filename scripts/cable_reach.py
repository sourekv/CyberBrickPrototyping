"""Reach of the battery cable: length of the lead of the 14500 battery from the CAD and the distances
from the battery end to the switch and to the transmitters on the default board (straight and along
the edges, X + Y)."""
import math
import sys
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import load  # noqa: E402
P = load(sys.argv)          # first argument: product (remote = default)
L = P.L

mods = P.mods
slot = P.slot
stl = next((ROOT / "resources" / "cad").rglob("*Battery-PC003*.stl"))
full_len = float(trimesh.load_mesh(stl).extents[1])
lead = full_len - mods["BAT"]["w"]
print(f"battery 14500: total {full_len:.1f} mm, body {mods['BAT']['w']:.1f} mm, lead with connector {lead:.1f} mm")

p = L.defaults()
placed, _ = L.layout(mods, slot, p)
bat = next(q for q in placed if q["code"] == "BAT")
sw = next(q for q in placed if q["code"] == "SW")
end = (bat["x"] + mods["BAT"]["w"] / 2, bat["y"])                   # wire exits at +x
print(f"battery end {end[0]:.1f} / {end[1]:.1f}, switch {sw['x']:.1f} / {sw['y']:.1f}")
for edge, dy in (("top", mods["SW"]["h"] / 2), ("bottom", -mods["SW"]["h"] / 2)):
    c = (sw["x"], sw["y"] + dy)
    print(f"  to the {edge} edge of the switch: straight {math.dist(end, c):.0f} mm, along the edges {abs(c[0]-end[0]) + abs(c[1]-end[1]):.0f} mm")
tx = [q for q in placed if q["code"] == "SLOT" and q["index"] < len(L.PREVIEW) and L.PREVIEW[q["index"]] == "TX"]
for q in tx:
    ox, oy = slot["place"]["TX"]
    c = (q["x"] + ox, q["y"] + oy - mods["TX"]["h"] / 2)                # bottom edge of the transmitter
    for name, a in (("battery end", end), ("top edge of the switch", (sw["x"], sw["y"] + mods["SW"]["h"] / 2))):
        print(f"transmitter {c[0]:+.0f}: from the {name}: straight {math.dist(a, c):.0f} mm, along the edges {abs(c[0]-a[0]) + abs(c[1]-a[1]):.0f} mm")
