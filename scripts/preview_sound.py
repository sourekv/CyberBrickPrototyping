"""Nahled rozlozeni testovaci platformy zvukoveho modulu (stejny layout.py jako Fusion skript).
Spousti ho scripts/preview_layout.py sound. Vystup: nahledy/rozlozeni_zvuk.png - nekolik sestav."""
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

P = load(name="sound")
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
    ("Vychozi: 14500, ozvucnice 30 ml stoji, 3 serva, 2 motory, 2 LED huby", {}),
    ("Ozvucnice 30 ml lezi", {"SpeakerLying": 1}),
    ("Box AAA, ozvucnice 15 ml, bez motoru", {"Battery": 2, "SpeakerBox": 15, "Motors": 0}),
    ("Jen zvuk: napajeni z USB, nic dalsiho", {"Battery": 0, "Servos": 0, "Motors": 0, "LedHubs": 0}),
]
fig, axs = plt.subplots(1, len(CONFIGS), figsize=(6 * len(CONFIGS), 7))
for ax, (title, over) in zip(np.atleast_1d(axs), CONFIGS):
    draw(ax, title, over)
fig.tight_layout()
out = P.root / "nahledy" / "rozlozeni_zvuk.png"
fig.savefig(out, dpi=80)
print(out)
