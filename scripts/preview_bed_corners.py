"""Zaobleni vnejsich rohu luzek (BedRound) proti skutecnym obrysum desek plosnych spoju
a vnejsi rohy sten mezi kanaly (stejny polomer) na jednom krizeni kanalu.
Vystup: nahledy/zaobleni_luzek.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.affinity import translate

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "fusion" / "CyberBrick_Remote"))
import layout as L  # noqa: E402
import prepare_slot as P  # noqa: E402

s = json.loads((P.MOD / "pozice.json").read_text(encoding="utf-8"))
p = L.defaults()
c = p["Clearance"]
fig, axs = plt.subplots(1, 3, figsize=(15, 5.5))

ax = axs[0]
e = s["env"]
ax.fill(*zip(*L.path_outline(L.bed_path((e[0] - c, e[1] - c, e[2] + c, e[3] + c), s["bed_fit"], p))),
        fill=False, color="k", lw=1.2)
for code, (dx, dy) in P.PLACE.items():
    ax.plot(*translate(P.pcb_outline(code), dx, dy).exterior.xy, lw=0.7, label=code)
ax.legend(fontsize=7)
ax.set_title(f"Luzko pozice (cerne) a obrysy desek, rohy {s['bed_fit']} mm (BedRound {p['BedRound']:g})", fontsize=9)

ax = axs[1]
m = P.mods["SW"]
ax.fill(*zip(*L.path_outline(L.bed_path((-m["w"] / 2 - c, -m["h"] / 2 - c, m["w"] / 2 + c, m["h"] / 2 + c),
                                        s["switch_bed_fit"], p))), fill=False, color="k", lw=1.2)
ax.plot(*P.pcb_outline("SW").exterior.xy, lw=0.7)
ax.set_title(f"Luzko vypinace a obrys desky, rohy {s['switch_bed_fit']} mm", fontsize=9)
ax = axs[2]
mods = P.mods
placed, poly = L.layout(mods, s, p)
ax.fill(*zip(*poly), color="#f2c94c")
for q in placed:
    r = L.item_rect(q, mods, s, p)
    ax.fill(*zip(*L.path_outline(L.bed_path(r, L.pocket_radii(q, placed, mods, s, p), p) if q["code"] in ("SLOT", "SW")
                                 else L.bed_path(r, [0] * 4, p))), color="#d9d9d9")
for q in placed:
    if q["code"] == "SLOT":
        cav = L.path_outline(s["cavity_paths"][L.slot_cavity_key(q, placed, p)])
        ax.fill(*zip(*[(q["x"] + x, q["y"] + y) for x, y in cav]), color="#8a6d3b", lw=0)
for r in L.passages(placed, mods, s, p):
    ax.fill(*zip(*L.path_outline(L.cut_path(r, placed, mods, s, p))), color="#4dabf7", lw=0)
for cc in L.channel_corners(placed, mods, s, p):
    ax.fill(*zip(*L.path_outline(cc)), color="#1c5d99", lw=0)
xs, ys = zip(*poly)
ax.set_xlim(min(xs) + 3, min(xs) + 85)
ax.set_ylim(min(ys) + 34, min(ys) + 116)
ax.set_title("Roh mrizky: sede bloky s dirami, hnede dutiny, modre kanaly", fontsize=9)
for ax in axs:
    ax.set_aspect("equal")
fig.tight_layout()
fig.savefig(ROOT / "nahledy" / "zaobleni_luzek.png", dpi=90)
print("hotovo")
