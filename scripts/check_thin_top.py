"""Check of the thin spots of the board without Fusion: from the layout (layout.py) it builds the cuts
at two levels and looks for material narrower than MIN_WALL mm. Output: list of spots (x, y, area).
  top        : beds of the slots and switches, channels, corner rounding, corner squares at the beds,
               strap slots, battery bed,
  below beds : channels with rounded corners, corner rounding, cavities of the slots and switches,
               battery bed."""
import sys
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import load  # noqa: E402
P = load(sys.argv)          # first argument: product (remote = default)
L = P.L

MIN_WALL = 0.8
mods = P.mods
slot = P.slot


def thin(name, outline, cuts):
    mat = Polygon(outline).difference(unary_union([c.buffer(0) for c in cuts]))
    h = MIN_WALL / 2
    bad = mat.difference(mat.buffer(-h).buffer(h))
    bad = [g for g in getattr(bad, "geoms", [bad]) if g.area > 0.05]
    print(f"{name}: thin spots under {MIN_WALL} mm: {len(bad)}")
    for g in bad:
        print(f"  x {g.centroid.x:7.1f}  y {g.centroid.y:7.1f}  area {g.area:.2f} mm2")
    return len(bad)


def check(name, p, test=None):
    placed, poly = L.layout(mods, slot, p, test)
    chans = [Polygon(L.path_outline(L.cut_path(r, placed, mods, slot, p))) for r in L.passages(placed, mods, slot, p)]
    chans += [Polygon(L.path_outline(c)) for c in L.channel_corners(placed, mods, slot, p)]
    top, deep = list(chans), list(chans)
    top += [box(*r) for r in L.bed_edge_squares(placed, mods, slot, p)]
    for q in placed:
        r = L.item_rect(q, mods, slot, p)
        if q["code"] == "SLOT":
            if L.post_height(p) > 0:          # raised blocks: no pocket, only the cavity is open
                top.append(Polygon([(q["x"] + x, q["y"] + y) for x, y in
                                    L.path_outline(L.cavity_path_sharp(slot, L.slot_cavity_key(q, placed, p), p))]))
            else:
                top.append(Polygon(L.path_outline(L.bed_path(r, L.pocket_radii(q, placed, mods, slot, p), p))))
            cav = L.path_outline(slot["cavity_paths"][L.slot_cavity_key(q, placed, p)])
            deep.append(Polygon([(q["x"] + x, q["y"] + y) for x, y in cav]))
        elif q["code"] == "SW":
            top.append(Polygon(L.path_outline(L.bed_path(r, L.pocket_radii(q, placed, mods, slot, p), p))))
            deep.append(Polygon([(q["x"] + x, q["y"] + y) for x, y in L.path_outline(L.flip_path(slot["switch_cavity"], q.get("flip")))]))
        else:
            top.append(box(*r))
            deep.append(box(*r))
            sl, _ = L.strap_rects(q, mods, p)
            for s in (L.strap_slot_paths(sl, p) if sl else []):
                top.append(Polygon(L.path_outline(s)))
                deep.append(Polygon(L.path_outline(s)))
    return thin(f"{name} top", poly, top) + thin(f"{name} below beds", poly, deep)


def check_blocks(p):
    """Raised blocks under the slot PCBs (CableGap > 0): slot pocket minus the cavity (each variant)
    and the screw holes."""
    if L.post_height(p) <= 0:
        return 0
    from shapely.geometry import Point
    holes = unary_union([Point(h).buffer(p["ScrewHoleDiameter"] / 2, 64) for h in slot["holes"]])
    q = {"code": "SLOT", "x": 0.0, "y": 0.0}
    bed = box(*L.slot_rect_local(slot, p))
    R = p.get("BedRound", 0.0)
    n = 0
    for key, cav in sorted(slot["cavity_paths"].items()):
        if not key.startswith("1"):          # the top is always open (layout.slot_cavity_key)
            continue
        cav = L.cavity_path_sharp(slot, key, p)
        mat = bed.difference(Polygon(L.path_outline(cav)).buffer(0))
        if R > 0:                            # convex vertical corners rounded with BedRound
            mat = mat.buffer(-R, join_style=1).buffer(R, join_style=1)
        mat = mat.difference(holes)
        n += thin(f"raised slot blocks (cavity {key}, height {L.post_height(p):g} mm)", list(mat.exterior.coords)
                  if mat.geom_type == "Polygon" else bed.exterior.coords, [] if mat.geom_type == "Polygon" else
                  [bed.difference(mat)])
    return n


p = L.defaults()
n = check("board", p) + check_blocks(p)
n += check("board CableGap 0", dict(p, CableGap=0))
for bt in ((1, 1), (1, 2), (2, 2), (1, 0)):          # every test piece of every battery set
    p = dict(L.defaults(), BatteryLeft=bt[0], BatteryRight=bt[1])
    n += sum(check(f"test piece {L.TEST_NAMES[t]} ({bt[0]}, {bt[1]})", p, t) for t in L.test_pieces(mods, slot, p))
sys.exit(1 if n else 0)
