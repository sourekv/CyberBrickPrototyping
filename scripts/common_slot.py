"""Design of the common slot: each module is shifted in the slot so that its mounting holes fall on
a common set of holes. It checks that:
  - the PCB fits into the common rectangle of the slot,
  - the holes are far enough apart,
  - no post under a hole collides with the leads under the PCB of another module.
Output: console + previews/common_slot.png"""
import json
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "fusion" / "common" / "modules"
mods = json.loads((MOD / "modules.json").read_text(encoding="utf-8"))

# placement of each module centre in the slot so that its holes hit the common set
PLACE = {
    "J2": (0.0, 2.5),       # holes (-14, 0), (14, 0)
    "J1": (0.0, 2.5),
    "BTN": (2.5, 0.0),      # holes (-9, 0), (14, 0)   - found by common_slot_search.py
    "RCK": (0.0, 4.25),     # holes (-10.5, 6.5), (10.5, 6.5)
    "TX": (0.0, 0.0),       # holes (+-14, +-12.5)
}                           # power switch and battery keep their own beds
BOSS_R = 2.2            # hole radius 1.1 + 1.1 mm material (same as the search)
MIN_HOLE_DIST = 3.6


def below_footprint(code):
    m = trimesh.load_mesh(MOD / mods[code]["preview"])
    tri = m.vertices[m.faces]
    sel = tri[:, :, 2].min(axis=1) < -0.2
    polys = [Polygon(t[:, :2]) for t in tri[sel]]
    polys = [p for p in polys if p.is_valid and p.area > 1e-4]
    return unary_union(polys).buffer(0.4)


holes, rects, foot = {}, {}, {}
for code, (cx, cy) in PLACE.items():
    m = mods[code]
    holes[code] = [(round(cx + hx, 3), round(cy + hy, 3)) for hx, hy, _ in m["holes"]]
    rects[code] = box(cx - m["w"] / 2, cy - m["h"] / 2, cx + m["w"] / 2, cy + m["h"] / 2)
    fp = below_footprint(code)
    foot[code] = translate(fp, cx, cy)

all_holes = sorted({h for hs in holes.values() for h in hs})
print("Common holes:", all_holes)
for a, b in combinations(all_holes, 2):
    d = np.hypot(a[0] - b[0], a[1] - b[1])
    if d < MIN_HOLE_DIST:
        print(f"  TOO CLOSE {a} {b}: {d:.2f}")
env = unary_union(list(rects.values())).bounds
print("PCB envelope:", [round(v, 2) for v in env], f"-> {env[2] - env[0]:.2f} x {env[3] - env[1]:.2f}")

for sets_name, codes in (("without transmitter", ["J2", "J1", "BTN", "RCK"]), ("with transmitter", list(PLACE))):
    hs = sorted({h for c in codes for h in holes[c]})
    print(f"\n== {sets_name}: {len(hs)} holes")
    bad = False
    for c in codes:
        for h in hs:
            if h in holes[c]:
                continue
            inter = foot[c].intersection(Point(h).buffer(BOSS_R)).area
            if inter > 0.05:
                bad = True
                print(f"  {c}: post of hole {h} collides with the leads under the PCB ({inter:.1f} mm2)")
    print("  no collisions" if not bad else "")

fig, axs = plt.subplots(1, len(PLACE), figsize=(3.4 * len(PLACE), 3.6))
for ax, code in zip(axs, PLACE):
    x0, y0, x1, y1 = env
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, color="0.5", ls="--"))
    r = rects[code].bounds
    ax.add_patch(plt.Rectangle(r[:2], r[2] - r[0], r[3] - r[1], fill=False, color="k"))
    for g in getattr(foot[code], "geoms", [foot[code]]):
        ax.fill(*g.exterior.xy, color="r", alpha=0.3)
    for h in all_holes:
        own = h in holes[code]
        ax.add_patch(plt.Circle(h, BOSS_R, color="b" if own else "0.6", fill=False))
        ax.plot(*h, "b." if own else "k.")
    ax.set_title(f"{code} (red = leads under the PCB)", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlim(x0 - 3, x1 + 3)
    ax.set_ylim(y0 - 3, y1 + 3)
fig.tight_layout()
fig.savefig(ROOT / "previews" / "common_slot.png", dpi=85)
