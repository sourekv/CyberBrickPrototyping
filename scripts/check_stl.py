"""Kontrola exportu z Fusion (STL): rozmery, uzavrenost, pocet teles a tenka mista v rezech.
Pouziti: python scripts/check_stl.py [vyrobek] [soubor.stl ...]
  bez souboru: hlavni dil vyrobku (remote = Deska_ovladace.stl) a vsechny Zkusebni_dil*.stl
Tenke misto = material uzsi nez MIN_WALL mm v rezu v dane vysce."""
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import PRODUCTS  # noqa: E402

MIN_WALL = 0.8
LEVELS = (1.0, 2.0, 4.0, 6.0, 7.5, 8.2, 8.8, 9.5, 9.9)


def check(path):
    m = trimesh.load_mesh(path)
    size = m.bounds[1] - m.bounds[0]
    print(f"{path.name}: {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, uzavreny {'ano' if m.is_watertight else 'ne'}, "
          f"teles {len(m.split(only_watertight=False))}, objem {m.volume / 1000:.1f} cm3")
    z0 = m.bounds[0][2]
    found = 0
    for z in LEVELS:
        s = m.section(plane_origin=[0, 0, z0 + z], plane_normal=[0, 0, 1])
        if s is None:
            continue
        p2, _ = s.to_2D(to_2D=np.eye(4))
        mat = unary_union(list(p2.polygons_full))
        h = MIN_WALL / 2
        bad = mat.difference(mat.buffer(-h).buffer(h))
        bad = [g for g in getattr(bad, "geoms", [bad]) if g.area > 0.05]
        for g in bad:
            b = g.bounds
            print(f"  z {z:4.1f}: tenke misto x {b[0]:.1f}..{b[2]:.1f}  y {b[1]:.1f}..{b[3]:.1f}  plocha {g.area:.2f} mm2")
        found += len(bad)
    print(f"  tenkych mist pod {MIN_WALL} mm: {found}")
    return found


args = sys.argv[1:]
prod = args.pop(0) if args and args[0] in PRODUCTS else "remote"
files = [Path(a) for a in args] or [ROOT / (PRODUCTS[prod]["board"] + ".stl")] + sorted(ROOT.glob("Zkusebni_dil*.stl"))
sys.exit(1 if sum(check(f) for f in files) else 0)
