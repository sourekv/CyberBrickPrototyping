"""Preview of the receiver board layout from the top (the same layout.py and holders() as the Fusion
script): yellow = holders on the board, white = pockets, magenta = strap slots (dashed: groove on the
bottom), blue = holes. Run by scripts/preview_layout.py receiver.
Output: previews/layout_receiver.png - several assemblies."""
import json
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
SLOT = json.loads((P.mod_dir / "slot.json").read_text(encoding="utf-8"))   # switch cavity of the remote
COLORS = {"RX": "#4dabf7", "SND": "#51cf66", "BAT": "#f59f00", "AAA": "#f59f00", "SW": "#f59f00",
          "MOT": "#ae3ec9", "LH": "#e64980", "LED": "#e64980", "SRV": "#868e96"}


def draw_mesh(ax, code, x, y, turn, flip=False):
    v = meshes[code].vertices[meshes[code].faces][:, :, :2]
    if flip:                                   # turned by 180 degrees (receiver: power connector to the front)
        v = -v
    if turn:                                   # turned by 90 degrees (LED hub across the row)
        v = v[:, :, ::-1] * [1, -1]
    ax.add_collection(PolyCollection(v + [x, y], facecolor="0.25", edgecolor="none", alpha=0.12))


def shape_patch(s, **kw):
    if s[0] == "rect":
        x0, y0, x1, y1 = s[1:]
        return plt.Rectangle((x0, y0), x1 - x0, y1 - y0, **kw)
    if s[0] == "circle":
        return plt.Circle((s[1], s[2]), s[3], **kw)
    if s[0] == "path":
        return plt.Polygon(L.path_outline(s[1]), closed=True, **kw)
    return plt.Polygon(s[1], closed=True, **kw)


def draw(ax, title, over):
    p = L.defaults()
    p.update(over)
    placed, poly = L.layout(mods, p)
    ax.fill(*zip(*poly), color="#f2c94c", alpha=0.35)
    if p["RimHeight"] > 0:
        ax.fill(*zip(*L.rim_inner(poly, p)), color="white", alpha=0.6)
    H = p["BoardThickness"]
    for s, *_ in L.power_blocks([L.holders(q, mods, p) for q in placed], poly, p):   # batteries and switches
        ax.add_patch(shape_patch(s, color="#e0a800", alpha=0.75, lw=0))
    for q in placed:
        code, x, y, w, h = q["code"], q["x"], q["y"], q["w"], q["h"]
        col = COLORS.get(code, "k")
        hd = L.holders(q, mods, p)
        joins = list(hd["join"]) + ([hd["tray"]] if "tray" in hd else [])
        for s, z0, z1, *_ in joins:
            ax.add_patch(shape_patch(s, color="#e0a800", alpha=0.75, lw=0))
        for s, z0, z1 in hd["cut"]:
            through = z0 <= 0.0 and z1 >= H          # strap slot through the plate
            groove = z0 <= 0.0 and z1 < H
            if groove:
                ax.add_patch(shape_patch(s, fill=False, color="m", lw=0.8, ls="--"))
            else:
                ax.add_patch(shape_patch(s, color="m" if through else "white", lw=0, zorder=3 if through else 2))
        if "switch" in hd:                           # the tray of the remote: bed and cavity
            ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, color="white", lw=0, zorder=2))
            cav = L.path_outline(SLOT["switch_cavity"])
            if cav:
                ax.add_patch(plt.Polygon([(x + a, y + b) for a, b in cav], closed=True, fill=False,
                                         color="0.4", lw=0.6, zorder=3))
            for hx, hy, _ in mods["SW"]["holes"]:
                ax.add_patch(plt.Circle((x + hx, y + hy), p["ScrewHoleDiameter"] / 2, color="b", zorder=4))
        if "battery" in hd:                          # the tray of the remote: bed, slots, groove
            ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, color="white", lw=0, zorder=2))
            slots, groove = hd["battery_strap"]
            if groove:
                for path in L.strap_slot_paths(slots, p):
                    ax.add_patch(shape_patch(("path", path), color="m", lw=0, zorder=3))
                ax.add_patch(shape_patch(("path", L.strap_groove_path(groove, p)), fill=False, color="m",
                                         lw=0.8, ls="--"))
        for hx, hy, _, d in hd["holes"]:
            ax.add_patch(plt.Circle((hx, hy), d / 2, color="b", zorder=4))
        if code == "MOT":                                # the disc on top
            dsc = L.disc_shapes(p)
            ax.plot(*zip(*[(x + a, y + b) for a, b in dsc["outline"]]), color="k", lw=0.6)
        if code.startswith("BOX"):
            ax.add_patch(plt.Circle((x, y), w / 2, fill=False, color="#1c7ed6", lw=1))
            ax.text(x, y, q["label"], ha="center", va="center", fontsize=7, color="#1c7ed6")
            continue
        ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fill=False, color=col, lw=0.8))
        if code in meshes and code != "MOT":
            draw_mesh(ax, code, x, y, q["turn"], q.get("flip", False))
        horn = mods["SRV"].get("horns", {}).get(str(int(round(p.get("ServoHorn", 0)))))
        if code == "SRV" and horn and (P.mod_dir / horn).exists():     # the servo horn on the shaft
            hv = trimesh.load_mesh(P.mod_dir / horn)
            ax.add_collection(PolyCollection(hv.vertices[hv.faces][:, :, :2] + [x, y], facecolor="#e8590c",
                                             edgecolor="none", alpha=0.25))
        if code == "SND":
            m = mods["SND"]
            ax.fill(*zip(*[(x + a, y + b) for a, b in m["outline"]]), color=col, alpha=0.15, lw=0)
            for name, cn in m["connectors"].items():
                ax.text(x + cn["x"], y + cn["y"], name, ha="center", va="center", fontsize=6, color="g")
        ax.text(x, y - h / 2 - 0.8, q["label"], ha="center", va="top", fontsize=6, color="r")
    xs, ys = zip(*poly)
    ax.set_title(f"{title}\n{max(xs) - min(xs):.0f} x {max(ys) - min(ys):.0f} mm", fontsize=9)
    ax.set_aspect("equal")
    ax.autoscale()


CONFIGS = [
    ("Default: 14500, 30 ml speaker box standing, 3 servos, 2 motors standing, 2 LED hubs", {}),
    ("4 LEDs per hub", {"LedsPerHub": 4}),
    ("Box AAA, 15 ml speaker box, no motors", {"Battery": 2, "SpeakerBox": 15, "Motors": 0}),
    ("No sound module: 4 servos, 2 motors, 2 LED hubs", {"SoundModules": 0, "Servos": 4}),
    ("Most: 2 receivers, 2 sound modules, 2x 14500, 6 servos",
     {"Receivers": 2, "SoundModules": 2, "Battery": 1, "Battery2": 1, "Servos": 6}),
]
fig, axs = plt.subplots(1, len(CONFIGS), figsize=(6 * len(CONFIGS), 7))
for ax, (title, over) in zip(np.atleast_1d(axs), CONFIGS):
    draw(ax, title, over)
fig.tight_layout()
out = P.root / "previews" / "layout_receiver.png"
fig.savefig(out, dpi=80)
print(out)
