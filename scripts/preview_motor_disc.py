"""Nahled kotouce na hrideli motoru 030 (smer a rychlost otaceni) a rezy drzaky motoru
na desce prijimace (vez nastojato, podstavec nalezato). Rozmery z fusion/CyberBrickReceiver/layout.py (PARAMS, disc_shapes) a z dat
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
a2.text(0, bt + 1.0, "konektor, okno pro kabel dopredu", ha="center", fontsize=7)
a2.set_title(f"A) motor nastojato ve vezi {top - bt:.0f} mm nad deskou:\nplechovka na rimse, kotouc vodorovne nahore",
             fontsize=9)
a2.set_aspect("equal")
a2.autoscale()

# section: motor lying on a pedestal under an arch, the disc upright in front of the can
flats = mot["can"]["flats"]
ped = bt + L.MOT_PEDESTAL
axis = ped + flats / 2
a3.fill([-45, 25, 25, -45], [0, 0, bt, bt], color="#f2c94c", alpha=0.6)                     # plate
x_face = 0.0
a3.fill([x_face - can_l, x_face, x_face, x_face - can_l], [bt, bt, ped, ped], color="#f2c94c", alpha=0.6)
a3.fill([x_face - can_l, x_face, x_face, x_face - can_l], [ped, ped, ped + flats, ped + flats], color="#adb5bd")
a3.plot([x_face, x_face + mot["shaft"]["len"]], [axis, axis], color="k", lw=2)
hx = x_face + 1.0
a3.fill([hx, hx + p["DiscHubLength"], hx + p["DiscHubLength"], hx], [axis - hd] * 2 + [axis + hd] * 2, color="#e8590c")
dx = hx + p["DiscHubLength"]
a3.fill([dx, dx + p["DiscThickness"], dx + p["DiscThickness"], dx], [axis - R, axis - R, axis + R, axis + R],
        color="#e8590c")
mid = x_face - can_l / 2
a3.fill([mid - 3, mid + 3, mid + 3, mid - 3], [ped + flats + c, ped + flats + c, ped + flats + c + 1.6,
                                               ped + flats + c + 1.6], color="#f2c94c", alpha=0.9)
a3.text(mid, ped + flats + 3.0, "oblouk", ha="center", fontsize=7)
a3.text(x_face - can_l / 2, bt + 2.5, "podstavec", ha="center", fontsize=7)
a3.set_title(f"B) motor nalezato na podstavci {L.MOT_PEDESTAL:g} mm:\nkotouc svisle pred motorem, {axis - R - bt:.0f} mm nad deskou",
             fontsize=9)
a3.set_aspect("equal")
a3.autoscale()
fig.tight_layout()
out = P.root / "nahledy" / "kotouc_motoru.png"
fig.savefig(out, dpi=90)
print(out)
