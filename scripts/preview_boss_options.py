"""Nahled moznosti spojeni sloupku a pruchodu pro kabely na dvou sousednich pozicich (pohled shora).
Vystup: nahledy/moznosti_sloupku.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
FUS = ROOT / "fusion" / "CyberBrick_Remote"
sys.path.insert(0, str(FUS))
import layout as L  # noqa: E402

slot = json.loads((FUS / "moduly" / "pozice.json").read_text(encoding="utf-8"))
p = L.defaults()
GAP, LED, EDGE = p["ModuleGap"], p["Ledge"], p["EdgeMargin"]
BOSS_R, HOLE_R, RIB = p["BossDiameter"] / 2, p["ScrewHoleDiameter"] / 2, 1.6
ex0, ey0, ex1, ey1 = slot["env"]
c = p["Clearance"]
W = ex1 - ex0 + 2 * c
ORIGINS = [(-(W + GAP) / 2, 0.0), ((W + GAP) / 2, 0.0)]

C_SOLID, C_CAV, C_BOSS, C_RIB, C_PASS = "#f2c94c", "#8a6d3b", "#e0a800", "#d9480f", "#4dabf7"


def slot_parts(ox, oy):
    bed = box(ox + ex0 - c, oy + ey0 - c, ox + ex1 + c, oy + ey1 + c)
    inner = box(ox + ex0 + LED, oy + ey0 + LED, ox + ex1 - LED, oy + ey1 - LED)
    feet = unary_union([Polygon([(ox + x, oy + y) for x, y in q]) for q in slot["cavities"]])
    holes = [(ox + x, oy + y) for x, y in slot["holes"]]
    bosses = [Point(h).buffer(min(BOSS_R, r)) for h, r in zip(holes, slot["boss_r"])]
    return bed, inner, feet, holes, bosses


def ribs_to_ledge(inner, feet, holes):
    """Shortest straight rib from each boss to the ledge that misses the parts under the PCB."""
    out = []
    x0, y0, x1, y1 = inner.bounds
    for hx, hy in holes:
        cands = [((hx, hy), (x0, hy)), ((hx, hy), (x1, hy)), ((hx, hy), (hx, y0)), ((hx, hy), (hx, y1))]
        cands.sort(key=lambda s: LineString(s).length)
        for s in cands:
            r = LineString(s).buffer(RIB / 2, cap_style=2)
            if not r.intersects(feet):
                out.append(r)
                break
    return out


def draw(ax, geom, color, alpha=1.0, z=1):
    gs = getattr(geom, "geoms", [geom])
    for g in gs:
        if g.is_empty:
            continue
        ax.fill(*g.exterior.xy, color=color, alpha=alpha, lw=0, zorder=z)


def board_box():
    xa = ORIGINS[0][0] + ex0 - c - EDGE
    xb = ORIGINS[1][0] + ex1 + c + EDGE
    return box(xa, ey0 - c - EDGE - 14, xb, ey1 + c + EDGE)


def option(ax, kind):
    board = board_box()
    parts = [slot_parts(*o) for o in ORIGINS]
    ax.fill(*board.exterior.xy, color=C_SOLID, lw=0)
    if kind == "common":
        # one cavity under the whole board, ledge frames and bosses joined to the outer wall by ribs
        wall = 2.0
        cav = board.buffer(-wall, join_style=2)
        draw(ax, cav, C_CAV, 0.85, 2)
        for bed, inner, feet, holes, bosses in parts:
            for g in getattr(bed.difference(inner).difference(feet), "geoms", [bed.difference(inner).difference(feet)]):
                ax.fill(*g.exterior.xy, color=C_SOLID, lw=0, zorder=3)
                for i in g.interiors:
                    ax.fill(*i.xy, color=C_CAV, lw=0, zorder=3)
            draw(ax, unary_union(bosses), C_BOSS, 1, 4)
            draw(ax, unary_union(ribs_to_ledge(inner, feet, holes)), C_RIB, 1, 4)
        bx0, by0, bx1, by1 = cav.bounds
        g0 = parts[0][0].bounds
        g1 = parts[1][0].bounds
        ribs = []
        for x in (g0[0] + 6, g0[2] - 6, g1[0] + 6, g1[2] - 6):
            ribs += [box(x - RIB / 2, by0, x + RIB / 2, g0[1]), box(x - RIB / 2, g0[3], x + RIB / 2, by1)]
        for y in (g0[1] + 6, g0[3] - 6):
            ribs += [box(bx0, y - RIB / 2, g0[0], y + RIB / 2), box(g1[2], y - RIB / 2, bx1, y + RIB / 2),
                     box(g0[2], y - RIB / 2, g1[0], y + RIB / 2)]
        draw(ax, unary_union(ribs), C_RIB, 1, 3)
    else:
        for bed, inner, feet, holes, bosses in parts:
            draw(ax, unary_union([inner, feet]), C_CAV, 0.85, 2)
            if kind == "ribs":
                draw(ax, unary_union(ribs_to_ledge(inner, feet, holes) + bosses), C_RIB, 1, 3)
                draw(ax, unary_union(bosses), C_BOSS, 1, 4)
            else:   # merge close bosses into blocks
                merged = unary_union([b.buffer(1.5) for b in bosses]).buffer(-1.5)
                draw(ax, merged.difference(feet), C_BOSS, 1, 4)
        # cable passages through the wall between the slots and down to the switch / battery row
        g0, g1 = parts[0][0].bounds, parts[1][0].bounds
        pas = [box(g0[2] - LED - 0.5, -5, g1[0] + LED + 0.5, 5)]
        for g in (g0, g1):
            mx = (g[0] + g[2]) / 2 - 8
            pas.append(box(mx - 5, g[1] - EDGE - 14, mx + 5, g[1] + LED + 0.5))
        draw(ax, unary_union(pas), C_PASS, 0.9, 3)
        ax.text(0, ey0 - c - EDGE - 12, "k vypinaci a baterii", ha="center", fontsize=7)
    for _, _, _, holes, _ in parts:
        for h in holes:
            ax.add_patch(plt.Circle(h, HOLE_R, color="k", zorder=5))
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])


TITLES = {
    "ribs": "A  Zebra v pozici + pruchody\nsloupky spojene zebry s okrajem luzka,\nkabely pruchody ve stenach (modre)",
    "common": "B  Jedna spolecna dutina\ncela deska dutá, okraje luzek a sloupky\njeden ram, zebra k obvodove stene",
    "merge": "C  Sloucit blizke sloupky\nsloupky blizko sebe = jeden blok,\nkabely pruchody ve stenach (modre)",
}
fig, axs = plt.subplots(1, 3, figsize=(18, 6.2))
for ax, k in zip(axs, TITLES):
    option(ax, k)
    ax.set_title(TITLES[k], fontsize=10)
handles = [plt.Rectangle((0, 0), 1, 1, color=col) for col in (C_SOLID, C_CAV, C_BOSS, C_RIB, C_PASS)]
fig.legend(handles, ["plny material / okraj luzka", "dutina", "sloupek", "zebro", "pruchod pro kabely"],
           loc="lower center", ncol=5, fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(ROOT / "nahledy" / "moznosti_sloupku.png", dpi=80)
print("hotovo")
