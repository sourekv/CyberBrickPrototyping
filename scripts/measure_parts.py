"""Prints the size (bounding box) of the STL models of the parts in resources/cad."""
from pathlib import Path

import trimesh

root = Path(__file__).resolve().parent.parent / "resources" / "cad"
for stl in sorted(root.rglob("*.stl")):
    m = trimesh.load_mesh(stl)
    lo, hi = m.bounds
    size = hi - lo
    print(f"{stl.stem[:55]:55s} size {size[0]:6.2f} x {size[1]:6.2f} x {size[2]:6.2f}"
          f"   min {lo.round(2)}  max {hi.round(2)}")
