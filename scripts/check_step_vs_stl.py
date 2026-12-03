"""Compares the range of the CARTESIAN_POINT coordinates in the STEP with the bounding box of the STL
(whether the coordinates match) and prints the profile of the 14500 battery along its length (width
of the section), to tell the battery body from the cable."""
import re
from pathlib import Path

import numpy as np
import trimesh

CAD = Path(__file__).resolve().parent.parent / "resources" / "cad"
num = r"([-+\d.Ee]+)"
pat = re.compile(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*" + num + r"\s*,\s*" + num + r"\s*,\s*" + num)
for stl in sorted(CAD.rglob("*.stl")):
    steps = [p for p in stl.parent.iterdir() if p.suffix.lower() in (".stp", ".step")]
    if not steps:
        continue
    txt = steps[0].read_text(errors="ignore")
    pts = np.array([[float(v) for v in m] for m in pat.findall(txt)])
    m = trimesh.load_mesh(stl)
    units = re.findall(r"SI_UNIT\s*\(\s*([.\w$]*)\s*,\s*\.METRE\.", txt)
    print(f"{stl.stem[:50]:50s} STEP min {pts.min(0).round(2)} max {pts.max(0).round(2)}  "
          f"STL min {m.bounds[0].round(2)} max {m.bounds[1].round(2)}  units {units[:1]}"
          f"  NEXT_ASSEMBLY {txt.count('NEXT_ASSEMBLY_USAGE_OCCURRENCE')}")

bat = trimesh.load_mesh(next(CAD.rglob("*Battery-PC003.stl")))
print("\nBattery: profile along Y (width x, height z)")
for y in np.arange(bat.bounds[0][1] + 0.5, bat.bounds[1][1], 4.0):
    s = bat.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        print(f"  y={y:7.2f}  nothing")
        continue
    v = s.vertices
    print(f"  y={y:7.2f}  x {v[:, 0].min():.1f}..{v[:, 0].max():.1f}  z {v[:, 2].min():.1f}..{v[:, 2].max():.1f}")
