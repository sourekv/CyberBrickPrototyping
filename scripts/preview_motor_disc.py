"""Nahled kotouce na hrideli motoru 030 (smer a rychlost otaceni) a rez motorem nastojato v bloku
desky prijimace. Rozmery z fusion/CyberBrick_Receiver/layout.py (PARAMS, disc_shapes) a z dat
modulu MOT. Vystup: nahledy/kotouc_motoru.png"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import load  # noqa: E402

P = load(name="receiver")
L, mods = P.L, P.mods
p = L.defaults()
d = L.disc_shapes(p)
mot = mods["MOT"]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5.5))
# disc seen from above
a1.fill(*zip(*d["outline"]), color="#f2c94c")
for s in d["slots"]:
    a1.fill(*zip(*s), color="white", ec="k", lw=0.5)
a1.add_patch(plt.Circle((0, 0), d["hub"] / 2, fill=False, color="k", lw=0.8, ls="--"))
a1.add_patch(plt.Circle((0, 0), d["hole"] / 2, color="white", ec="k", lw=0.8))
a1.annotate("zarez = znacka pro otacky", (p["DiscDiameter"] / 2 - 1.5, 0), (4, -15), fontsize=8,
            arrowprops={"arrowstyle": "->"})
a1.set_title(f"Kotouc shora: prumer {p['DiscDiameter']:.0f} mm, {int(p['DiscArms'])} spiralove prorezy, "
             f"dira {p['DiscHole']} mm", fontsize=9)
a1.set_aspect("equal")
a1.autoscale()

# section: motor standing in its block, disc on the shaft
R = p["DiscDiameter"] / 2
can_l, can_d = mot["w"], mot["can"]["d"]
c = p["Clearance"]
floor = p["FloorThickness"]
top = p["MotorBlockHeight"]
bt = p["BoardThickness"]
wall = p["ServoBlockWall"]
pocket = can_d / 2 + c
a2.fill([-40, 40, 40, -40], [0, 0, bt, bt], color="#f2c94c", alpha=0.6)                     # board
a2.fill([-pocket - wall, pocket + wall, pocket + wall, -pocket - wall], [bt, bt, top, top],
        color="#f2c94c", alpha=0.6)                                                       # block
a2.fill([-pocket, pocket, pocket, -pocket], [floor, floor, top, top], color="white")      # pocket
z0 = top - can_l                                    # can flush with the top of the block
a2.fill([-can_d / 2, can_d / 2, can_d / 2, -can_d / 2], [z0, z0, top, top], color="#adb5bd")
a2.plot([0, 0], [top, top + mot["shaft"]["len"]], color="k", lw=2)                          # shaft
hz = top + 1.0                                      # hub 1 mm above the motor face
a2.fill([-p["DiscHubDiameter"] / 2, p["DiscHubDiameter"] / 2] * 1 + [p["DiscHubDiameter"] / 2, -p["DiscHubDiameter"] / 2],
        [hz, hz, hz + p["DiscHubLength"], hz + p["DiscHubLength"]], color="#e8590c")
dz = hz + p["DiscHubLength"]
a2.fill([-R, R, R, -R], [dz, dz, dz + p["DiscThickness"], dz + p["DiscThickness"]], color="#e8590c")
a2.fill([-pocket, -pocket + 4, -pocket + 4, -pocket], [floor, floor, z0, z0], color="#4dabf7", alpha=0.6)
a2.text(0, floor + 0.6, "vyvody dnem do kanalu", ha="center", fontsize=7)
a2.set_title(f"Rez: motor nastojato v bloku {top:.1f} mm, kotouc nad celem motoru", fontsize=9)
a2.set_aspect("equal")
a2.autoscale()
fig.tight_layout()
out = P.root / "nahledy" / "kotouc_motoru.png"
fig.savefig(out, dpi=90)
print(out)
