"""Mapa der zkusebniho dilu Pozice: ktera dira patri ke kteremu prvku.
Vystup: nahledy/diry_zkusebnich_dilu.png (pohled shora, X vpravo, Y od uzivatele)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "fusion" / "CyberBrick_Remote" / "moduly"
slot = json.loads((MOD / "pozice.json").read_text(encoding="utf-8"))
mods = json.loads((MOD / "moduly.json").read_text(encoding="utf-8"))

NAMES = {"J2": "joystick", "BTN": "tlačítko", "RCK": "kolébka", "TX": "vysílač"}
COLORS = {"J2": "tab:blue", "BTN": "tab:green", "RCK": "tab:orange", "TX": "tab:red"}
LETTERS = "ABCDEFGHI"


def path_pts(path):
    pts = []
    for seg in path:
        pts += [tuple(p) for p in seg[1:]]
    return pts


def holes_sorted():
    # poradi: shora dolu, zleva doprava
    return sorted((tuple(h) for h in slot["holes"]), key=lambda h: (-h[1], h[0]))


def users(h):
    return [c for c, hs in slot["uses"].items()
            if c in NAMES and any(abs(h[0] - u[0]) < 1e-6 and abs(h[1] - u[1]) < 1e-6 for u in hs)]


def main():
    fig, ax = plt.subplots(figsize=(8, 7.5))
    x0, y0, x1, y1 = slot["env"]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=1.5, ec="black"))
    cav = path_pts(slot["cavity_path"])
    ax.fill([p[0] for p in cav], [p[1] for p in cav], color="0.85", zorder=0)
    ax.text(0, -8, "dutina\n(vývody prvků)", ha="center", va="center", fontsize=8, color="0.4")
    # obrysy desek plosnych spoju v pozici
    for c in NAMES:
        dx, dy = slot["place"][c]
        ex0, ey0, ex1, ey1 = mods[c]["xy_extent"]
        ax.add_patch(Rectangle((ex0 + dx, ey0 + dy), ex1 - ex0, ey1 - ey0, fill=False,
                               ls="--", lw=1, ec=COLORS[c]))
    for i, h in enumerate(holes_sorted()):
        us = users(h)
        ax.add_patch(Circle(h, 1.1, color=COLORS[us[0]] if us else "gray", zorder=3))
        label = LETTERS[i] + ": " + ", ".join(NAMES[c] for c in us)
        off = (-1, 1.6) if h[0] < 0 else (1, 1.6)
        if h[1] == 0:                       # radek s E, F, G: popisky pod dirou, at se neprekryvaji
            off = (off[0] + (2 if h[0] == -9 else 0), -2.6)
        ax.text(h[0] + off[0], h[1] + off[1], label, fontsize=8, zorder=4,
                ha="right" if h[0] < 0 else "left")
    ax.set_xlim(-30, 30)
    ax.set_ylim(-20, 20)
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.set_xlabel("X (mm), vpravo")
    ax.set_ylabel("Y (mm), od uživatele")
    ax.set_title("Zkušební díl Pozice: díry pro šrouby M2,5 a prvky\n"
                 "(čárkovaně obrys desky prvku, šedě dutina)", fontsize=10)
    out = ROOT / "nahledy" / "diry_zkusebnich_dilu.png"
    fig.savefig(out, dpi=130, bbox_inches="tight")
    for i, h in enumerate(holes_sorted()):
        print(LETTERS[i], h, [NAMES[c] for c in users(h)])
    print("ulozeno", out)


if __name__ == "__main__":
    main()
