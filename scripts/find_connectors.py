"""Vypise samostatna telesa zjednodusenych modulu (ramec modulu, spodek desky plosneho spoje Z = 0),
aby slo najit konektory SH1.0 / XH2.54 a jejich stranu (nad / pod deskou)."""
import json
import sys
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "fusion" / "CyberBrick_Remote" / "moduly"
mods = json.loads((MOD / "moduly.json").read_text(encoding="utf-8"))
codes = sys.argv[1:] or [k for k, v in mods.items() if v["kind"] == "pcb"]
for code in codes:
    m = trimesh.load_mesh(MOD / mods[code]["preview"])
    print(f"== {code} {mods[code]['label']}")
    for b in sorted(m.split(only_watertight=False), key=lambda b: b.bounds[0][2]):
        (x0, y0, z0), (x1, y1, z1) = b.bounds
        if x1 - x0 > 25 and y1 - y0 > 10 and z1 - z0 < 2:
            continue                                    # the PCB itself
        print(f"  x {x0:6.1f}..{x1:6.1f}  y {y0:6.1f}..{y1:6.1f}  z {z0:5.2f}..{z1:5.2f}"
              f"  ({x1 - x0:.1f} x {y1 - y0:.1f} x {z1 - z0:.1f})")
