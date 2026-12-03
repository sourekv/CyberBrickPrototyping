"""Preview of the remote board with common slots (the same layout.py as the Fusion script).
Output: previews/layout_remote.png - several assemblies, with a sample fitting in the slots."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
if len(sys.argv) > 1 and sys.argv[1] == "receiver":  # receiver board (own preview)
    import runpy
    runpy.run_path(str(Path(__file__).resolve().parent / "preview_receiver.py"), run_name="__main__")
    sys.exit(0)
from product import load  # noqa: E402
P = load(sys.argv)          # first argument: product (remote = default)
L = P.L

mods = P.mods
slot = P.slot
meshes = {k: trimesh.load_mesh(P.mod_dir / v["preview"]) for k, v in mods.items()}


def draw_mesh(ax, code, x, y, alpha=0.12, turn=False):
    v = meshes[code].vertices[meshes[code].faces][:, :, :2]
    if turn:                                  # turned by 180 degrees
        v = -v
    v = v + [x, y]
    ax.add_collection(PolyCollection(v, facecolor="0.25", edgecolor="none", alpha=alpha))


CONFIGS = [
    ("BatteryLeft 1, BatteryRight 1: 2x 14500 with switch", {"BatteryLeft": 1, "BatteryRight": 1}),
    ("BatteryLeft 1, BatteryRight 2: 14500 and box AAA", {"BatteryLeft": 1, "BatteryRight": 2}),
    ("BatteryLeft 1, BatteryRight 0: one 14500 in the middle", {"BatteryLeft": 1, "BatteryRight": 0}),
    ("2 x 3 slots, BatteryLeft 2, BatteryRight 2: 2x AAA", {"SlotColumns": 2, "SlotRows": 3, "BatteryLeft": 2, "BatteryRight": 2}),
    ("Test piece: slot", {"_test": "SLOT"}),
    ("Test piece: switch", {"_test": "SW"}),
    ("Test piece: battery 14500", {"_test": "BAT"}),
    ("Test piece: box AAA", {"_test": "AAA"}),
]
fig, axs = plt.subplots(2, 4, figsize=(20, 13))
for ax in axs.flat[len(CONFIGS):]:
    ax.axis("off")
for ax, (title, over) in zip(axs.flat, CONFIGS):
    p = L.defaults()
    p.update(over)
    placed, poly = L.layout(mods, slot, p, over.get("_test"))
    ax.fill(*zip(*poly), color="#f2c94c", alpha=0.6)
    for q in placed:
        r = L.item_rect(q, mods, slot, p)
        if q["code"] in ("SLOT", "SW"):     # beds with rounded corners (BedRound), as cut
            ax.fill(*zip(*L.path_outline(L.bed_path(r, L.pocket_radii(q, placed, mods, slot, p), p))),
                    fill=False, color="k", lw=0.8)
        else:
            ax.add_patch(plt.Rectangle(r[:2], r[2] - r[0], r[3] - r[1], fill=False, color="k", lw=0.8))
        if q["code"] == "SLOT":
            cav = L.path_outline(slot["cavity_paths"][L.slot_cavity_key(q, placed, p)])
            ax.fill(*zip(*[(q["x"] + x, q["y"] + y) for x, y in cav]), color="#8a6d3b", alpha=0.6, lw=0, zorder=2)
            for x, y in slot["holes"]:
                ax.add_patch(plt.Circle((q["x"] + x, q["y"] + y), p["ScrewHoleDiameter"] / 2, color="b", zorder=4))
            code = L.PREVIEW[q["index"]] if q["index"] < len(L.PREVIEW) else None
            if code:
                ox, oy = slot["place"][code]
                draw_mesh(ax, code, q["x"] + ox, q["y"] + oy, 0.06)
                ax.text(q["x"], r[3] + 1.0, code, ha="center", va="bottom", fontsize=7, color="r")
        else:
            draw_mesh(ax, q["code"], q["x"], q["y"], turn=bool(q.get("flip")))
            sl, gr = L.strap_rects(q, mods, p) if mods[q["code"]]["kind"] == "battery" else ([], None)
            if gr:
                ax.plot(*zip(*(L.path_outline(L.strap_groove_path(gr, p)) + L.path_outline(L.strap_groove_path(gr, p))[:1])),
                        color="m", lw=0.8, ls="--")
            for sp in (L.strap_slot_paths(sl, p) if sl else []):
                ax.fill(*zip(*L.path_outline(sp)), color="m", lw=0, zorder=3)
            ax.text(q["x"], q["y"], q["code"], ha="center", va="center", fontsize=8, color="r")
    for r in L.passages(placed, mods, slot, p):
        ax.fill(*zip(*L.path_outline(L.cut_path(r, placed, mods, slot, p))), color="#4dabf7", lw=0, zorder=3)
    for c in L.channel_corners(placed, mods, slot, p):
        ax.fill(*zip(*L.path_outline(c)), color="#4dabf7", lw=0, zorder=3)
    xs, ys = zip(*poly)
    ax.set_title(f"{title}\n{max(xs) - min(xs):.0f} x {max(ys) - min(ys):.0f} mm", fontsize=9)
    ax.set_aspect("equal")
    ax.autoscale()
fig.tight_layout()
fig.savefig(ROOT / "previews" / "layout_remote.png", dpi=80)
print("done")
