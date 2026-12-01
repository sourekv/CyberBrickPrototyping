"""Porovna rozsah souradnic CARTESIAN_POINT ve STEP s bounding boxem STL (zda sedi souradnice)
a vypise profil baterie 14500 po delce (sirku rezu), aby slo oddelit telo baterie od kabelu."""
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
          f"STL min {m.bounds[0].round(2)} max {m.bounds[1].round(2)}  jednotky {units[:1]}"
          f"  NEXT_ASSEMBLY {txt.count('NEXT_ASSEMBLY_USAGE_OCCURRENCE')}")

bat = trimesh.load_mesh(next(CAD.rglob("*Battery-PC003.stl")))
print("\nBaterie: profil po ose Y (sirka x, vyska z)")
for y in np.arange(bat.bounds[0][1] + 0.5, bat.bounds[1][1], 4.0):
    s = bat.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    if s is None:
        print(f"  y={y:7.2f}  nic")
        continue
    v = s.vertices
    print(f"  y={y:7.2f}  x {v[:, 0].min():.1f}..{v[:, 0].max():.1f}  z {v[:, 2].min():.1f}..{v[:, 2].max():.1f}")
