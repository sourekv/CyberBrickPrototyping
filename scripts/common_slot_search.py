"""Searches for the shift of the button (BTN) and the rocker (RCK) in the common slot so that:
  - their holes do not collide with the leads under the PCB of any other module (ring HOLE_R around the hole),
  - the holes of the other modules do not collide with their leads,
  - the PCB fits into the envelope of the joystick / transmitter (34 x 31.5 mm),
  - as few new holes as possible are added (sharing holes with the joystick / transmitter).
The joysticks and the transmitter are fixed (holes +-14 / 0 and +-14 / +-12.5).
Variants: BTN / RCK turned by 0 / 90 / 180 / 270 degrees."""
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
MOD = ROOT / "fusion" / "common" / "modules"
mods = json.loads((MOD / "modules.json").read_text(encoding="utf-8"))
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
    print(f"\n===== {'with transmitter' if with_tx else 'without transmitter'} =====")
    others = dict(FIXED)
    for code in ("BTN", "RCK"):
        r = search(code, others, with_tx)
        if not r:
            print(f"{code}: no valid placement")
            break
        n, _, _, _, ang, cx, cy, holes = r[0]
        print(f"{code}: turn {ang}, centre ({cx}, {cy}), holes {[(float(a), float(b)) for a, b in holes]}, "
              f"new holes {n}  (options {len(r)}, of them without turning {sum(1 for x in r if not x[1])})")
        others[code] = placed(code, cx, cy, ang)
        others[code] = others[code] + ((ang, cx, cy),)
    else:
        use = {k: v for k, v in others.items() if with_tx or k != "TX"}
        allh = sorted({(float(a), float(b)) for v in use.values() for a, b in v[0]})
        print("Common hole set:", allh)
        # full cross check: every hole a module does not use must be clear of its parts below the PCB
        bad = [(k, h) for k, v in use.items() for h in allh
               if h not in [(float(a), float(b)) for a, b in v[0]] and v[2].intersects(Point(h).buffer(HOLE_R))]
        dmin = min(math.dist(a, b) for i, a in enumerate(allh) for b in allh[i + 1:])
        print("Collisions:", bad or "none", f" smallest hole distance {dmin:.2f} mm")
        rects = unary_union([v[1] for v in use.values()]).bounds
        print("PCB envelope:", [round(x, 2) for x in rects])
