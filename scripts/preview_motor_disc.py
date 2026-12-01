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

fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(16, 5.5))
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
a2.set_title(f"A) motor nastojato v bloku {top:.1f} mm:\nkotouc vodorovne nahore, cteni shora", fontsize=9)
a2.set_aspect("equal")
a2.autoscale()

# section: motor lying on a flat on the top face, held by a clip; the disc stands upright at the
# front of the motor and dips into a slot in the board (the axis is only flats / 2 above the face)
flats = mot["can"]["flats"]
axis = bt + flats / 2
slot_d = max(0.0, R + 1.0 - flats / 2)               # slot depth below the top face, 1 mm free
a3.fill([-45, 25, 25, -45], [0, 0, bt, bt], color="#f2c94c", alpha=0.6)                     # board
x_face = 0.0                                          # front face of the can (shaft side) at x = 0
a3.fill([x_face - can_l, x_face, x_face, x_face - can_l], [bt, bt, bt + flats, bt + flats], color="#adb5bd")
a3.plot([x_face, x_face + mot["shaft"]["len"]], [axis, axis], color="k", lw=2)              # shaft
hx = x_face + 1.0
a3.fill([hx, hx + p["DiscHubLength"], hx + p["DiscHubLength"], hx],
        [axis - p["DiscHubDiameter"] / 2] * 2 + [axis + p["DiscHubDiameter"] / 2] * 2, color="#e8590c")
dx = hx + p["DiscHubLength"]
a3.fill([dx, dx + p["DiscThickness"], dx + p["DiscThickness"], dx], [axis - R, axis - R, axis + R, axis + R],
        color="#e8590c")
sx0, sx1 = dx - 1.0, dx + p["DiscThickness"] + 1.0
a3.fill([sx0, sx1, sx1, sx0], [bt - slot_d, bt - slot_d, bt, bt], color="white")             # slot
a3.fill([x_face - can_l * 0.75, x_face - can_l * 0.35, x_face - can_l * 0.35, x_face - can_l * 0.75],
        [bt, bt, bt + flats + 1.6, bt + flats + 1.6], color="#f2c94c", alpha=0.9)            # clip
a3.text(x_face - can_l * 0.55, bt + flats + 2.4, "spona", ha="center", fontsize=7)
a3.text(sx1 + 0.5, bt - slot_d / 2, f"sterbina {slot_d:.0f} mm", fontsize=7, va="center")
a3.set_title("B) motor nalezato na plosce:\nkotouc svisle pred motorem, cteni zepredu nebo z boku", fontsize=9)
a3.set_aspect("equal")
a3.autoscale()
fig.tight_layout()
out = P.root / "nahledy" / "kotouc_motoru.png"
fig.savefig(out, dpi=90)
print(out)
