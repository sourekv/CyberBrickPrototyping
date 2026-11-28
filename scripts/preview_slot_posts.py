"""Nahled jedne pozice: dutina, vyrezy pro vyvody, teleso sloupku a diry. Vystup: nahledy/pozice_sloupky.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
FUS = ROOT / "fusion" / "CyberBrick_Remote"
sys.path.insert(0, str(FUS))
import layout as L  # noqa: E402

slot = json.loads((FUS / "moduly" / "pozice.json").read_text(encoding="utf-8"))
p = L.defaults()
x0, y0, x1, y1 = slot["env"]
c, led = p["Clearance"], p["Ledge"]
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11, 6))
ax.add_patch(plt.Rectangle((x0 - c - 3, y0 - c - 3), x1 - x0 + 2 * c + 6, y1 - y0 + 2 * c + 6, color="#f2c94c"))
ax.add_patch(plt.Rectangle((x0 - c, y0 - c), x1 - x0 + 2 * c, y1 - y0 + 2 * c, fill=False, color="k", lw=0.6))
ax.fill(*zip(*L.path_outline(slot["cavity_path"])), color="#8a6d3b", lw=0)
for x, y in slot["holes"]:
    ax.add_patch(plt.Circle((x, y), p["ScrewHoleDiameter"] / 2, color="k"))
ax.set_aspect("equal")
ax.autoscale()
ax.set_title("Pozice: dutina jako jeden tvar (hneda), luzko (cara)", fontsize=9)
mods = json.loads((FUS / "moduly" / "moduly.json").read_text(encoding="utf-8"))
m = mods["SW"]
w, h = m["w"], m["h"]
ax2.add_patch(plt.Rectangle((-w / 2 - c - 3, -h / 2 - c - 3), w + 2 * c + 6, h + 2 * c + 6, color="#f2c94c"))
ax2.add_patch(plt.Rectangle((-w / 2 - c, -h / 2 - c), w + 2 * c, h + 2 * c, fill=False, color="k", lw=0.6))
ax2.fill(*zip(*L.path_outline(slot["switch_cavity"])), color="#8a6d3b", lw=0)
for hx, hy, _ in m["holes"]:
    ax2.add_patch(plt.Circle((hx, hy), p["ScrewHoleDiameter"] / 2, color="k"))
ax2.set_aspect("equal")
ax2.autoscale()
ax2.set_title("Luzko vypinace: dutina jako jeden tvar (hneda), luzko (cara)", fontsize=9)
fig.savefig(ROOT / "nahledy" / "pozice_sloupky.png", dpi=90)
print("hotovo")
