"""Check of the profiles of the channel sketch: simulates how Fusion makes profiles from rectangles in
one sketch (all closed areas) and compares the cut with the union of the rectangles.
When the cut is larger, the sketch closes an extra area (e.g. a whole slot)."""
import sys
from pathlib import Path

from shapely.geometry import box
from shapely.ops import polygonize, unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import load  # noqa: E402
P = load(sys.argv)          # first argument: product (remote = default)
L = P.L

mods = P.mods
slot = P.slot
p = L.defaults()
placed, _ = L.layout(mods, slot, p)
pas = L.passages(placed, mods, slot, p)


def cut_area(rects):
    faces = list(polygonize(unary_union([box(*r).exterior for r in rects])))
    return unary_union(faces).area, unary_union([box(*r) for r in rects]).area


a, b = cut_area(pas)
print(f"all in one sketch: cut {a:.0f} mm2, channels {b:.0f} mm2")
for i, g in enumerate(L.disjoint_groups(pas)):
    a, b = cut_area(g)
    print(f"group {i + 1} ({len(g)} rectangles): cut {a:.0f} mm2, channels {b:.0f} mm2")
