"""Nahled rozlozeni desky prijimace (stejny layout.py jako Fusion skript).
Spousti ho scripts/preview_layout.py receiver. Vystup: nahledy/rozlozeni_prijimac.png - nekolik sestav."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import PolyCollection

sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import load  # noqa: E402

P = load(name="receiver")
L, mods = P.L, P.mods
meshes = {k: trimesh.load_mesh(P.mod_dir / v["preview"]) for k, v in mods.items()
          if "preview" in v and (P.mod_dir / v["preview"]).exists()}
COLORS = {"RX": "#4dabf7", "SND": "#51cf66", "BAT": "#f59f00", "AAA": "#f59f00", "SW": "#f59f00",
          "MOT": "#ae3ec9", "LH": "#e64980", "LED": "#e64980", "SRV": "#868e96"}


def draw_mesh(ax, code, x, y, turn):
    v = meshes[code].vertices[meshes[code].faces][:, :, :2]
    if turn:                                   # turned by 90 degrees (LED hub across the row)
        v = v[:, :, ::-1] * [1, -1]
    ax.add_collection(PolyCollection(v + [x, y], facecolor="0.25", edgecolor="none", alpha=0.12))


def draw(ax, title, over):
    p = L.defaults()
    p.update(over)
    placed, poly = L.layout(mods, p)
    ax.fill(*zip(*poly), color="#f2c94c", alpha=0.6)
    for q in placed:
        code, x, y, w, h = q["code"], q["x"], q["y"], q["w"], q["h"]
        col = COLORS.get(code, "k")
        slots, groove = L.item_strap(q, p)
        for sx0, sy0, sx1, sy1 in slots:
            ax.add_patch(plt.Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0, color="m", lw=0, zorder=3))
        if groove:
            gx0, gy0, gx1, gy1 = groove
            ax.add_patch(plt.Rectangle((gx0, gy0), gx1 - gx0, gy1 - gy0, fill=False, color="m", lw=0.8, ls="--"))
        if code == "SRV":
            bx0, by0, bx1, by1 = L.servo_block(q, p)
            ax.add_patch(plt.Rectangle((bx0, by0), bx1 - bx0, by1 - by0, color="#adb5bd", alpha=0.5, lw=0))
        if code == "MOT" and L.motor_standing(p):      # block with the can, disc on top
            bx0, by0, bx1, by1 = L.motor_block(q, p)
            ax.add_patch(plt.Rectangle((bx0, by0), bx1 - bx0, by1 - by0, color="#adb5bd", alpha=0.5, lw=0))
            ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fill=False, color=col, lw=1))
            dsc = L.disc_shapes(p)
            ax.plot(*zip(*[(x + a, y + b) for a, b in dsc["outline"]]), color="k", lw=0.8)
            for s in dsc["slots"]:
                ax.fill(*zip(*[(x + a, y + b) for a, b in s]), color="k", lw=0)
            ax.text(x, y - p["DiscDiameter"] / 2 - 0.8, q["label"], ha="center", va="top", fontsize=6, color="r")
            continue
        if code == "MOT":                                # lying: upright disc in a slot of the board
            ds = L.motor_disc_slot(q, mods, p)
            sx0, sy0, sx1, sy1 = ds["slot"]
            ax.add_patch(plt.Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0, color="white", ec="k", lw=0.6, zorder=3))
            dx0, dx1, dy0, dy1 = ds["disc"]
            ax.add_patch(plt.Rectangle((dx0, dy0), dx1 - dx0, dy1 - dy0, color="#e8590c", zorder=4))
        if code.startswith("BOX"):
            if p["SpeakerLying"]:
                ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fill=False, color="#1c7ed6", lw=1))
            else:
                m = mods[code]
                ax.add_patch(plt.Circle((x, y), w / 2, fill=False, color="#1c7ed6", lw=1))
                ax.add_patch(plt.Circle((x, y), m["d"] / 2, fill=False, color="#1c7ed6", lw=0.6, ls="--"))
            ax.text(x, y, q["label"], ha="center", va="center", fontsize=7, color="#1c7ed6")
            continue
        ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fill=False, color=col, lw=1))
        if code in meshes:
            draw_mesh(ax, code, x + q.get("mx", 0.0), y, q["turn"])
        if code == "SND":
            m = mods["SND"]
            ax.fill(*zip(*[(x + a, y + b) for a, b in m["outline"]]), color=col, alpha=0.15, lw=0)
            for name, cn in m["connectors"].items():
                ax.text(x + cn["x"], y + cn["y"], name, ha="center", va="center", fontsize=6, color="g")
            u = m["usb_c"]
            ax.add_patch(plt.Rectangle((x + u["x"] - u["w"] / 2, y + u["y"] - 1), u["w"], 2 + u["overhang"],
                                       color="k", alpha=0.5))
        if code in ("RX", "SND"):
            for hx, hy, _ in mods[code]["holes"]:
                ax.add_patch(plt.Circle((x + hx, y + hy), p["ScrewHoleDiameter"] / 2, color="b", zorder=4))
        if code == "SRV":
            s = mods["SRV"]["shaft"]
            ax.add_patch(plt.Circle((x + s["x"], y + s["y"]), 2.5, fill=False, color="k", lw=0.8))
        ax.text(x, y - h / 2 - 0.8, q["label"], ha="center", va="top", fontsize=6, color="r")
    xs, ys = zip(*poly)
    ax.set_title(f"{title}\n{max(xs) - min(xs):.0f} x {max(ys) - min(ys):.0f} mm", fontsize=9)
    ax.set_aspect("equal")
    ax.autoscale()


CONFIGS = [
    ("Vychozi: 14500, ozvucnice 30 ml stoji, 3 serva, 2 motory nastojato, 2 LED huby", {}),
    ("Motory nalezato, ozvucnice 30 ml lezi, 4 LED u hubu", {"MotorStanding": 0, "SpeakerLying": 1, "LedsPerHub": 4}),
    ("Box AAA, ozvucnice 15 ml, bez motoru", {"Battery": 2, "SpeakerBox": 15, "Motors": 0}),
    ("Jen zvuk: napajeni z USB, nic dalsiho", {"Battery": 0, "Servos": 0, "Motors": 0, "LedHubs": 0}),
]
fig, axs = plt.subplots(1, len(CONFIGS), figsize=(6 * len(CONFIGS), 7))
for ax, (title, over) in zip(np.atleast_1d(axs), CONFIGS):
    draw(ax, title, over)
fig.tight_layout()
out = P.root / "nahledy" / "rozlozeni_prijimac.png"
fig.savefig(out, dpi=80)
print(out)
