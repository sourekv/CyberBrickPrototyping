"""Data of the common slot for the Fusion script: fusion/common/modules/slot.json

The slot (frame: slot centre, X to the right, Y away from the user):
  - envelope of all PCBs (the bed),
  - common set of mounting holes,
  - leads under the PCB of all modules (cavities, simplified polygons) - only for checking,
  - the slot cavity as one continuous shape with rounded corners (cavity_path: lines and arcs)
    that holds all the leads; the material around it forms the bed rim and the blocks with holes,
  - the switch cavity as one rounded rectangle, the block with the hole from the material on the
    right (switch_cavity),
  - the largest rounding of the corners of the slot bed and the switch bed that still misses the PCB
    outlines (bed_fit, switch_bed_fit; order bottom left, bottom right, top right, top left),
  - placement of the centre of each module in the slot.
The placement of the button and the rocker was found by scripts/common_slot_search.py. The script
checks everything again (leads in the cavity, wall around the holes, hole spacing) and stops on an
error.
"""
import json
import math
import sys
from pathlib import Path

import trimesh
from shapely.affinity import translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "fusion" / "common"))
from cb_geometry import path_outline  # noqa: E402
MOD = ROOT / "fusion" / "common" / "modules"
mods = json.loads((MOD / "modules.json").read_text(encoding="utf-8"))

PLACE = {"J2": (0.0, 2.5), "J1": (0.0, 2.5), "BTN": (2.5, 0.0), "RCK": (0.0, 4.25), "TX": (0.0, 0.0)}
HOLE_RING = 2.2          # radius around a hole that must stay solid
FOOT_GROW = 0.4          # margin around the parts under the PCB
MIN_DIST = 3.6
MIN_WALL_R = 2.0         # material radius around a hole inside the block (wall 0.9 mm at hole 2.2)
LEDGE = 1.2              # must match Ledge in layout.py (switch bed)
# cavity of the slot as ONE shape (polygon, counter-clockwise), every corner rounded with its
# own radius (x, y, r). Everything around it stays solid: the ledge and the blocks with the holes.
#   left  : vertical at x -6.9 (the parts in the middle start at x -6.1, the top notch at -6.4;
#           0.5 mm of room lets the top left corner be rounded around the notch)
#   right : vertical at x 8.4 with one bay around the joystick / button pins (x 7.6-9.9, y +-3.4)
#   top   : up to the PCB bed edge (connectors of the transmitter / joystick reach y 16)
#   bottom: down to y -14.9 (parts under the transmitter)
CAV_POLY = [(-6.9, -14.9, 1.5), (8.4, -14.9, 1.5), (8.4, -4.6, 1.5), (10.2, -3.8, 1.5),
            (10.2, 3.8, 1.5), (8.4, 4.6, 1.5), (8.4, None, 1.5), (-6.9, None, 1.0)]  # None = bed edge
BED_CLEARANCE = 0.3      # must match Clearance in layout.py
FILLET = 1.5             # radius of the rounded inner corners
SW_CAV_RIGHT = 5.0       # power switch: right edge of its cavity (pins end at x 1.9, hole at x 7.25)
OPEN_R = 1.5             # rounded corner of a hole block where the cavity opens into a channel
OPEN_OUT = 1.0           # the open cavity reaches this far into the channel
FIT_MARGIN = 0.2         # bed corner radius kept this much below the PCB outline (Clearance down to 0.1)
BOSS_R = 3.0             # boss radius (BossDiameter 6 mm), smaller where parts are closer


def footprint(code):
    m = trimesh.load_mesh(MOD / mods[code]["preview"])
    tri = m.vertices[m.faces]
    sel = tri[:, :, 2].min(axis=1) < -0.2
    polys = [Polygon(t[:, :2]) for t in tri[sel]]
    return unary_union([p for p in polys if p.is_valid and p.area > 1e-4]).buffer(FOOT_GROW)


def pcb_outline(code):
    """Real PCB outline of a module (its corners are rounded) in the module frame."""
    m = trimesh.load_mesh(MOD / mods[code]["preview"])
    sec = m.section(plane_origin=[0, 0, mods[code]["pcb_t"] / 2], plane_normal=[0, 0, 1])
    return max((Polygon([q[:2] for q in p]) for p in sec.discrete), key=lambda p: p.area)


def corner_fit(pcbs, rect):
    """Largest radius of each corner of the bed rect (BL, BR, TR, TL) whose rounding misses the
    PCB outlines grown by the clearance, minus FIT_MARGIN."""
    x0, y0, x1, y1 = rect
    grown = pcbs.buffer(BED_CLEARANCE)
    out = []
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        best = 0.0
        for i in range(1, 150):
            r = i * 0.1
            cut = box(min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r))
            cut = cut.difference(Point(cx + sx * r, cy + sy * r).buffer(r, 256))
            if cut.intersection(grown).area > 1e-3:
                break
            best = r
        out.append(round(max(0.0, best - FIT_MARGIN), 1))
    return out


def largest(g):
    """Largest polygon of a geometry (intersections may add slivers, lines or points)."""
    polys = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
    for p in getattr(g, "geoms", []):
        polys += [q for q in getattr(p, "geoms", []) if q.geom_type == "Polygon"]
    return max(polys, key=lambda p: p.area)


def fillet_path(pts, radii):
    """Closed polygon with every corner rounded by its radius (0 = sharp): list of segments
    ("line", a, b) and ("arc", a, mid, b); the radius is reduced where a side is too short."""
    import numpy as np
    P = [np.array(q, float) for q in pts]
    n = len(P)
    corners = []
    for i in range(n):
        v, pv, nx = P[i], P[i - 1], P[(i + 1) % n]
        r = radii[i]
        if r <= 0:
            corners.append(None)
            continue
        u1, u2 = (pv - v) / np.linalg.norm(pv - v), (nx - v) / np.linalg.norm(nx - v)
        th = math.acos(max(-1.0, min(1.0, float(u1 @ u2))))
        t = r / math.tan(th / 2)
        t = min(t, 0.45 * np.linalg.norm(pv - v), 0.45 * np.linalg.norm(nx - v))
        rr = t * math.tan(th / 2)
        b = (u1 + u2) / np.linalg.norm(u1 + u2)
        c = v + b * rr / math.sin(th / 2)
        corners.append((v + u1 * t, c - b * rr, v + u2 * t))
    segs = []
    for i in range(n):
        if corners[i] is None:
            b = P[i]
        else:
            a, mid, b = corners[i]
            segs.append(("arc", a.tolist(), mid.tolist(), b.tolist()))
        nxt = corners[(i + 1) % n]
        segs.append(("line", b.tolist(), (P[(i + 1) % n] if nxt is None else nxt[0]).tolist()))
    return [[k] + [[round(x, 4), round(y, 4)] for x, y in q] for k, *q in segs]


def slot_cavity(holes, polys, env, top_open=False, bot_open=False):
    """The slot cavity as one rounded shape; checks that it holds all parts under the PCBs and
    leaves enough material around the holes. An open side (a channel next to it) goes past the bed
    edge OPEN_OUT mm into the channel; the corners of the hole blocks there get OPEN_R."""
    top = env[3] + BED_CLEARANCE
    bot = env[1] - BED_CLEARANCE
    xl, xr = CAV_POLY[0][0], CAV_POLY[1][0]
    reach = OPEN_R / 0.45 + 0.2           # straight run along the bed edge so the fillet fits
    pts, radii = [], []
    for x, y, r in CAV_POLY:
        if bot_open and y is not None and abs(y - CAV_POLY[0][1]) < 1e-9:
            if x == xl:       # coming down the left side: out to the left, under, back in on the right
                pts += [(xl, bot), (xl - reach, bot), (xl - reach, bot - OPEN_OUT),
                        (xr + reach, bot - OPEN_OUT), (xr + reach, bot), (xr, bot)]
                radii += [OPEN_R, 0, 0, 0, 0, OPEN_R]
            continue
        if top_open and y is None:
            if x == xr:
                pts += [(xr, top), (xr + reach, top), (xr + reach, top + OPEN_OUT),
                        (xl - reach, top + OPEN_OUT), (xl - reach, top), (xl, top)]
                radii += [OPEN_R, 0, 0, 0, 0, OPEN_R]
            continue
        pts.append((x, top if y is None else y))
        radii.append(r)
    segs = fillet_path(pts, radii)
    cav = Polygon(path_outline(segs)).buffer(0)
    errors = []
    for p in polys:
        miss = p.difference(cav).area
        if miss > 0.05:
            errors.append(f"leads {[round(v, 1) for v in p.bounds]} outside the cavity ({miss:.2f} mm2)")
    for h in holes:
        if cav.distance(Point(h)) < MIN_WALL_R:
            errors.append(f"hole {h}: wall {cav.distance(Point(h)) - 1.1:.2f} mm")
    if errors:
        raise SystemExit("ERROR: slot cavity: " + "; ".join(errors))
    wall = min(cav.distance(Point(h)) for h in holes) - 1.1
    print(f"  slot cavity (open to the top {int(top_open)}, bottom {int(bot_open)}): one shape {cav.area:.0f} mm2, {len(segs)} segments, thinnest wall at a hole {wall:.2f} mm")
    return segs


def switch_cavity():
    """Power switch XA007: the cavity under its PCB as one rounded rectangle, like the slot.
    Left, top and bottom on the ledge, right edge SW_CAV_RIGHT so that the material on the right
    (a block from the ledge up to the cavity) carries the screw hole. In the switch frame."""
    m = mods["SW"]
    x0, y0 = -m["w"] / 2 + LEDGE, -m["h"] / 2 + LEDGE
    x1, y1 = SW_CAV_RIGHT, m["h"] / 2 - LEDGE
    segs = fillet_path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [FILLET] * 4)
    cav = Polygon(path_outline(segs)).buffer(0)
    feet = footprint("SW").buffer(-FOOT_GROW + 0.05)     # pins with 0.05 mm margin
    errors = []
    if feet.difference(cav).area > 0.05:
        errors.append(f"leads outside the cavity ({feet.difference(cav).area:.2f} mm2)")
    hx, hy, _ = m["holes"][0]
    wall = cav.distance(Point(hx, hy)) - 1.1
    if cav.distance(Point(hx, hy)) < MIN_WALL_R:
        errors.append(f"wall at the hole {wall:.2f} mm")
    if errors:
        raise SystemExit("ERROR: switch cavity: " + "; ".join(errors))
    print(f"  switch cavity: one shape {x1 - x0:.1f} x {y1 - y0:.1f} mm, wall at the hole {wall:.2f} mm")
    return segs


def main():
    holes, rects, feet = {}, [], []
    for code, (cx, cy) in PLACE.items():
        m = mods[code]
        holes[code] = [(round(cx + hx, 3), round(cy + hy, 3)) for hx, hy, _ in m["holes"]]
        rects.append(box(cx - m["w"] / 2, cy - m["h"] / 2, cx + m["w"] / 2, cy + m["h"] / 2))
        feet.append(translate(footprint(code), cx, cy))
    all_holes = sorted({h for hs in holes.values() for h in hs})
    env = unary_union(rects).bounds
    # cavity: union of all footprints, simplified, clipped to the envelope
    cav = unary_union(feet).simplify(0.15).intersection(box(*env))
    polys = list(cav.geoms) if isinstance(cav, MultiPolygon) else [cav]
    polys = [p for p in polys if p.area > 0.3]

    errors = []
    for h in all_holes:
        if any(p.intersects(Point(h).buffer(HOLE_RING)) for p in polys):
            errors.append(f"hole {h} reaches into the cavity")
    for i, a in enumerate(all_holes):
        for b in all_holes[i + 1:]:
            if math.dist(a, b) < MIN_DIST:
                errors.append(f"holes {a} {b} are closer than {MIN_DIST} mm")
    if errors:
        raise SystemExit("ERROR:\n" + "\n".join(errors))

    below = max(mods[c]["below"] for c in PLACE)
    feet_all = unary_union(feet)
    boss_r = [round(feet_all.distance(Point(h)), 2) for h in all_holes]
    cavity_path = slot_cavity(all_holes, polys, env)
    # variants by the channels next to the slot: key "<top open><bottom open>"
    cavity_paths = {f"{a}{b}": slot_cavity(all_holes, polys, env, bool(a), bool(b)) for a in (0, 1) for b in (0, 1)}
    c = BED_CLEARANCE
    bed = (env[0] - c, env[1] - c, env[2] + c, env[3] + c)
    bed_fit = corner_fit(unary_union([translate(pcb_outline(k), *v) for k, v in PLACE.items()]), bed)
    sw = mods["SW"]
    sw_fit = corner_fit(pcb_outline("SW"), (-sw["w"] / 2 - c, -sw["h"] / 2 - c, sw["w"] / 2 + c, sw["h"] / 2 + c))
    data = {
        "env": [round(v, 3) for v in env],
        "holes": [list(h) for h in all_holes],
        "cavities": [[[round(x, 3), round(y, 3)] for x, y in list(p.exterior.coords)[:-1]] for p in polys],
        "boss_r": boss_r,
        "switch_cavity": switch_cavity(),
        "cavity_path": cavity_path,
        "cavity_paths": cavity_paths,
        "bed_fit": bed_fit,
        "switch_bed_fit": sw_fit,
        "below": below,
        "place": {c: list(v) for c, v in PLACE.items()},
        "uses": {c: [list(h) for h in hs] for c, hs in holes.items()},
    }
    (MOD / "slot.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"Envelope {env[2] - env[0]:.2f} x {env[3] - env[1]:.2f} mm, holes {len(all_holes)}, "
          f"cavities {len(polys)} ({sum(len(p.exterior.coords) for p in polys)} points), leads under the PCB max {below} mm")
    print(f"  largest bed corner rounding (bottom left, bottom right, top right, top left): "
          f"slot {bed_fit}, switch {sw_fit} mm")
    for h, r in zip(all_holes, boss_r):
        print(f"  hole {h}: post up to diameter {2 * r:.1f} mm")


if __name__ == "__main__":
    main()
