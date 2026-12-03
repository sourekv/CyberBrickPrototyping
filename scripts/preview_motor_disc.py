"""Preview of the disc on the shaft of the 030 motor (direction and speed of rotation) and a section
through the motor holder on the receiver board (the motor always standing in its tower). Sizes from
fusion/CyberBrickReceiver/layout.py (PARAMS, disc_shapes) and the MOT module data.
Output: previews/motor_disc.png"""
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
a1.annotate("notch = mark for counting turns", (p["DiscDiameter"] / 2 - 1.5, 0), (4, -15), fontsize=8,
            arrowprops={"arrowstyle": "->"})
a1.set_title(f"Disc from the top: diameter {p['DiscDiameter']:.0f} mm, {int(p['DiscArms'])} spiral slots, "
             f"hole {p['DiscHole']} mm", fontsize=9)
a1.set_aspect("equal")
a1.autoscale()

# section: motor standing in its tower on the plate, the can on a ledge, the disc on the shaft
R = p["DiscDiameter"] / 2
can_l, can_d = mot["w"], mot["can"]["d"]
c = p["Clearance"]
bt = p["BoardThickness"]
wall = p["HolderWall"]
q = {"x": 0.0, "y": 0.0, "w": can_d + 2 * c, "h": mot["can"]["flats"] + 2 * c}
tw = L.motor_tower(q, mods, p)
top, ledge = tw["top"], tw["ledge"]
pocket = can_d / 2 + c
a2.fill([-40, 40, 40, -40], [0, 0, bt, bt], color="#f2c94c", alpha=0.6)                     # plate
for s in (-1, 1):                                                                         # tower walls
    a2.fill([s * pocket, s * (pocket + wall), s * (pocket + wall), s * pocket], [bt, bt, top, top],
            color="#f2c94c", alpha=0.6)
for s in (-1, 1):                                                                         # ledge
    a2.fill([s * 3.0, s * pocket, s * pocket, s * 3.0], [ledge - L.MOT_LEDGE] * 2 + [ledge] * 2,
            color="#f2c94c", alpha=0.6)
a2.fill([-can_d / 2, can_d / 2, can_d / 2, -can_d / 2], [ledge, ledge, ledge + can_l, ledge + can_l], color="#adb5bd")
a2.fill([-5, 5, 5, -5], [ledge - L.MOT_REAR, ledge - L.MOT_REAR, ledge, ledge], color="#adb5bd", alpha=0.6)
z_face = ledge + can_l
a2.plot([0, 0], [z_face, z_face + mot["shaft"]["len"]], color="k", lw=2)                    # shaft
hz = z_face + 1.0                                   # hub 1 mm above the motor face
hd = p["DiscHubDiameter"] / 2
a2.fill([-hd, hd, hd, -hd], [hz, hz, hz + p["DiscHubLength"], hz + p["DiscHubLength"]], color="#e8590c")
dz = hz + p["DiscHubLength"]
a2.fill([-R, R, R, -R], [dz, dz, dz + p["DiscThickness"], dz + p["DiscThickness"]], color="#e8590c")
a2.text(0, bt + 1.0, "connector, cable window to the front", ha="center", fontsize=7)
a2.set_title(f"Motor standing in a tower {top - bt:.0f} mm above the board:\ncan on a ledge, disc horizontal at the top",
             fontsize=9)
a2.set_aspect("equal")
a2.autoscale()

fig.tight_layout()
out = P.root / "previews" / "motor_disc.png"
fig.savefig(out, dpi=90)
print(out)
