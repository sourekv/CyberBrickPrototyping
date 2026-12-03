"""Section through the 14500 battery bed (the same profile as battery_cradle in the Fusion script).
Output: previews/battery_bed.png"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import load  # noqa: E402
P = load(sys.argv)          # first argument: product (remote = default)
L = P.L

m = P.mods["BAT"]
p = L.defaults()
c, H, fl = p["Clearance"], p["BoardThickness"], L.battery_floor(p)
pr = m["profile"]
r, yc = pr["r"], pr["w"] / 2 - pr["r"]
R = r + c
zc = fl + R


def arc(cx, a0, a1, n=24):
    return [(cx + R * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             zc + R * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


bed = [(-yc - R, H)] + arc(-yc, 180, 270) + arc(yc, 270, 360) + [(yc + R, H)]
w = yc + R + 6
fig, ax = plt.subplots(figsize=(7, 4))
ax.fill([-w, w, w, -w], [0, 0, H, H], color="#f2c94c")
ax.fill(*zip(*(bed + [(-yc - R, H)])), color="white")
if L.strap_on(p):
    # strap slots right next to the bed (through the board) and the groove on the bottom
    t, d = p["StrapSlot"], p["StrapDepth"]
    yb = pr["w"] / 2 + c
    ov = L.STRAP_INTO                      # the slots reach this far into the bed
    for y in (-yb - t, yb - ov):
        ax.fill([y, y + t + ov, y + t + ov, y], [0, 0, H, H], color="white")
    ax.fill([-yb - t, yb + t, yb + t, -yb - t], [0, 0, d, d], color="white")
    # the strap (magenta): over the pack, down through the slots, under the board in the groove
    ys = yb + t / 2                      # strap runs in the middle of the slots
    rs = ys - yc                         # around the top corners of the pack
    zt = fl + pr["h"] - r                # centres of the top corner arcs
    th = [math.radians(180 - 180 * i / 40) for i in range(41)]
    top = [(math.copysign(yc, math.cos(a)) + rs * math.cos(a), zt + rs * math.sin(a)) for a in th]
    ax.plot(*zip(*([(-ys, zt), (-ys, d / 2), (ys, d / 2), (ys, zt)])), color="m", lw=2)
    ax.plot(*zip(*top), color="m", lw=2)
pack = plt.matplotlib.patches.FancyBboxPatch((-pr["w"] / 2 + r, fl + r), pr["w"] - 2 * r, pr["h"] - 2 * r,
                                             boxstyle=f"round,pad={r}", fill=False, color="k", lw=1)
ax.add_patch(pack)
ax.set_aspect("equal")
ax.set_xlim(-w, w)
ax.set_ylim(-1, fl + pr["h"] + 3)
ax.set_title(f"Section through the 14500 battery bed: rounding r {r:.2f} mm, clearance {c} mm, board {H:g} mm, floor {fl:g} mm\n"
             f"strap (magenta) {p['StrapWidth']:g} mm: slots {p['StrapSlot']:g} mm, groove on the bottom {p['StrapDepth']:g} mm",
             fontsize=9)
fig.savefig(ROOT / "previews" / "battery_bed.png", dpi=90)
print("done")
