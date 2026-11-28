"""Hleda posunuti tlacitka (BTN) a kolebky (RCK) v jednotne pozici tak, aby:
  - jejich diry nekolidovaly s vyvody pod deskou zadneho jineho prvku (krouzek HOLE_R kolem diry),
  - diry ostatnich prvku nekolidovaly s jejich vyvody,
  - deska se vesla do obalky joysticku / vysilace (34 x 31,5 mm),
  - pribylo co nejmene novych der (sdileni der s joystickem / vysilacem).
Joysticky a vysilac jsou pevne (diry +-14 / 0 a +-14 / +-12,5).
Varianty: s otocenim BTN / RCK o 0 / 90 / 180 / 270 stupnu."""
import json
import math
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from shapely.affinity import rotate, translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "fusion" / "CyberBrick_Remote" / "moduly"
mods = json.loads((MOD / "moduly.json").read_text(encoding="utf-8"))
HOLE_R = 2.2            # hole radius 1.1 + 1.1 mm material around it
MIN_DIST = 3.6
ENV = box(-17.0, -15.5, 17.0, 16.0)


def footprint(code):
    m = trimesh.load_mesh(MOD / mods[code]["preview"])
    tri = m.vertices[m.faces]
    sel = tri[:, :, 2].min(axis=1) < -0.2
    polys = [Polygon(t[:, :2]) for t in tri[sel]]
    return unary_union([p for p in polys if p.is_valid and p.area > 1e-4]).buffer(0.4)


def placed(code, cx, cy, ang):
    m = mods[code]
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    holes = [(round(cx + c * hx - s * hy, 3), round(cy + s * hx + c * hy, 3)) for hx, hy, _ in m["holes"]]
    rect = translate(rotate(box(-m["w"] / 2, -m["h"] / 2, m["w"] / 2, m["h"] / 2), ang, origin=(0, 0)), cx, cy)
    fp = translate(rotate(FOOT[code], ang, origin=(0, 0)), cx, cy)
    return holes, rect, fp


FOOT = {c: footprint(c) for c in ("J2", "J1", "BTN", "RCK", "TX")}
FIXED = {"J2": placed("J2", 0, 2.5, 0), "J1": placed("J1", 0, 2.5, 0), "TX": placed("TX", 0, 0, 0)}


def ok_holes_vs(holes, fps):
    return all(not fp.intersects(Point(h).buffer(HOLE_R)) for h in holes for fp in fps)


def search(code, others, with_tx):
    """All valid placements of `code`, best first."""
    fixed = {k: v for k, v in others.items() if with_tx or k != "TX"}
    base_holes = sorted({h for v in fixed.values() for h in v[0]})
    res = []
    for ang in (0, 90, 180, 270):
        for cx, cy in product(np.arange(-8, 8.01, 0.25), np.arange(-10, 10.01, 0.25)):
            holes, rect, fp = placed(code, cx, cy, ang)
            if not ENV.buffer(1e-6).contains(rect):
                continue
            new = [h for h in holes if h not in base_holes]
            if any(math.dist(h, b) < MIN_DIST for h in new for b in base_holes):
                continue
            if not ok_holes_vs(holes, [v[2] for k, v in fixed.items()]):
                continue
            if not ok_holes_vs([h for h in base_holes if h not in holes], [fp]):
                continue
            dmin = min([math.dist(h, b) for h in new for b in base_holes] + [99.0])
            res.append((len(new), ang != 0, -round(min(dmin, 8.0), 1), abs(cx) + abs(cy), ang, float(cx), float(cy), holes))
    res.sort()
    return res


for with_tx in (False, True):
    print(f"\n===== {'s vysilacem' if with_tx else 'bez vysilace'} =====")
    others = dict(FIXED)
    for code in ("BTN", "RCK"):
        r = search(code, others, with_tx)
        if not r:
            print(f"{code}: zadne platne umisteni")
            break
        n, _, _, _, ang, cx, cy, holes = r[0]
        print(f"{code}: otoceni {ang}, stred ({cx}, {cy}), diry {[(float(a), float(b)) for a, b in holes]}, "
              f"novych der {n}  (moznosti {len(r)}, z toho bez otoceni {sum(1 for x in r if not x[1])})")
        others[code] = placed(code, cx, cy, ang)
        others[code] = others[code] + ((ang, cx, cy),)
    else:
        use = {k: v for k, v in others.items() if with_tx or k != "TX"}
        allh = sorted({(float(a), float(b)) for v in use.values() for a, b in v[0]})
        print("Spolecna sada der:", allh)
        # full cross check: every hole a module does not use must be clear of its parts below the PCB
        bad = [(k, h) for k, v in use.items() for h in allh
               if h not in [(float(a), float(b)) for a, b in v[0]] and v[2].intersects(Point(h).buffer(HOLE_R))]
        dmin = min(math.dist(a, b) for i, a in enumerate(allh) for b in allh[i + 1:])
        print("Kolize:", bad or "zadne", f" nejmensi vzdalenost der {dmin:.2f} mm")
        rects = unary_union([v[1] for v in use.values()]).bounds
        print("Obalka desek:", [round(x, 2) for x in rects])
