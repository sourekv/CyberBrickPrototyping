"""Finds the PCB in the STL of each part: the axis normal to the PCB, the level and thickness of the
PCB, its outline and the mounting holes (round holes in the section through the PCB).

Output: a table in the console + resources/pcb_analysis.json (coordinates in the STL frame).
"""
import json
import math
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / "resources" / "cad"


def plate_levels(m, ax):
    """Levels along axis `ax` with the most area of faces facing +-ax (rounded to 0.05 mm)."""
    n = m.face_normals[:, ax]
    sel = np.abs(n) > 0.99
    lv = np.round(m.triangles_center[sel, ax] / 0.05) * 0.05
    areas = m.area_faces[sel]
    acc = {}
    for level, a, s in zip(lv, areas, np.sign(n[sel])):
        key = (round(float(level), 2), int(s))
        acc[key] = acc.get(key, 0.0) + a
    return sorted(acc.items(), key=lambda kv: -kv[1])


def circle_fit(pts):
    c = pts.mean(axis=0)
    r = np.linalg.norm(pts - c, axis=1)
    return c, r.mean(), r.std()


def analyze(path):
    m = trimesh.load_mesh(path)
    best = None
    for ax in range(3):
        lv = plate_levels(m, ax)
        if lv and (best is None or lv[0][1] > best[1][0][1]):
            best = (ax, lv)
    ax, lv = best
    # PCB: biggest face level; its opposite face is the nearest level with opposite normal
    (top, s_top), a_top = lv[0]
    opp = [(lvl, a) for (lvl, s), a in lv if s == -s_top and 0.6 < abs(lvl - top) < 2.2 and a > 0.3 * a_top]
    other = min(opp, key=lambda t: abs(t[0] - top))[0] if opp else top - s_top * 1.6
    mid = (top + other) / 2
    thick = abs(top - other)
    normal = [0, 0, 0]
    normal[ax] = 1
    sec = m.section(plane_origin=[mid if i == ax else 0 for i in range(3)], plane_normal=normal)
    axes2 = [i for i in range(3) if i != ax]
    res = {"file": str(path.relative_to(CAD)), "normal_axis": "xyz"[ax], "pcb_side": "+" if s_top > 0 else "-",
           "pcb_face": top, "pcb_other_face": other, "pcb_thickness": round(thick, 2),
           "plane_axes": ["xyz"[i] for i in axes2], "bounds": m.bounds.round(3).tolist()}
    if sec is None:
        res["error"] = "no section"
        return res
    loops = []
    for d in sec.discrete:
        p = d[:, axes2]
        x0, y0 = p.min(axis=0)
        x1, y1 = p.max(axis=0)
        area = 0.5 * abs(np.dot(p[:-1, 0], p[1:, 1]) - np.dot(p[1:, 0], p[:-1, 1]))
        c, r, rs = circle_fit(p[:-1])
        loops.append({"bbox": [round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)], "area": round(area, 2),
                      "circle": bool(rs < 0.05 * max(r, 1e-6) and len(p) > 8),
                      "center": c.round(3).tolist(), "d": round(float(2 * r), 3), "npts": len(p)})
    loops.sort(key=lambda l: -l["area"])
    res["outline"] = loops[0]
    res["holes"] = [l for l in loops[1:] if l["circle"]]
    res["other_loops"] = [l for l in loops[1:] if not l["circle"]]
    # keep the polygon of the largest loop for drawing the bed
    big = max(sec.discrete, key=lambda d: np.ptp(np.asarray(d)[:, axes2], axis=0).prod())
    res["outline_pts"] = big[:, axes2].round(3).tolist()
    return res


def main():
    out = []
    for stl in sorted(CAD.rglob("*.stl")):
        if "Screw" in stl.name or "Battery" in stl.name:
            continue
        r = analyze(stl)
        out.append(r)
        print(f"\n== {stl.stem}")
        print(f"  normal {r['normal_axis']}{r['pcb_side']}, PCB {r['pcb_face']} / {r['pcb_other_face']}"
              f" (thickness {r['pcb_thickness']}), plane axes {r['plane_axes']}")
        if "outline" in r:
            o = r["outline"]
            b = o["bbox"]
            print(f"  outline bbox {b}  ->  {b[2]-b[0]:.2f} x {b[3]-b[1]:.2f}, area {o['area']}, points {o['npts']}")
            for h in r["holes"]:
                print(f"  hole d={h['d']:.2f} centre {h['center']}")
            for l in r["other_loops"]:
                print(f"  other opening bbox {l['bbox']} area {l['area']}")
    (ROOT / "resources" / "pcb_analysis.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
