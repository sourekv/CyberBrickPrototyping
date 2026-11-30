"""Kontrola profilu nacrtu kanalu: simuluje, jak Fusion sklada profily z obdelniku v jednom
nacrtu (vsechny uzavrene plochy), a porovna vyrez se sjednocenim obdelniku.
Kdyz je vyrez vetsi, nacrt uzavira navic plochu (napr. celou pozici)."""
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
print(f"vse v jednom nacrtu: vyrez {a:.0f} mm2, kanaly {b:.0f} mm2")
for i, g in enumerate(L.disjoint_groups(pas)):
    a, b = cut_area(g)
    print(f"skupina {i + 1} ({len(g)} obdelniku): vyrez {a:.0f} mm2, kanaly {b:.0f} mm2")
