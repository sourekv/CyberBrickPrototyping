"""Transform of the module STEP files into the board frame for the sample fitting from STEP (ShowModules 2).

The STEP and STL from Bambu have a different origin and orientation. The Fusion script
fusion/CyberBrickStepExport saves each STEP as STL to resources/step_stl/<code>.stl; this script
aligns it with the original STL (24 axis rotations, then ICP) and writes
step_to_board = stl_to_board * (STEP -> STL), a 4x4 matrix in mm, to fusion/common/modules/modules.json.
It prints the remaining deviation.

Order: prepare_modules.py, Fusion CyberBrickStepExport (once), align_step.py.
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
MODS = ROOT / "fusion" / "common" / "modules" / "modules.json"
STEP_STL = ROOT / "resources" / "step_stl"
MAX_DEV = 0.2          # mm, mean deviation still accepted


def rotations():
    """The 24 proper rotations that map axes onto axes."""
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for i, (j, s) in enumerate(zip(perm, signs)):
                R[i, j] = s
            if np.linalg.det(R) > 0:
                out.append(R)
    return out


def deviation(pts, tree):
    return float(tree.query(pts)[0].mean())


def align(step, stl):
    """4x4 matrix mapping the STEP mesh onto the STL mesh, and the mean deviation (mm)."""
    # units: Fusion may write the STL in cm
    ext_s, ext_a = np.sort(step.extents), np.sort(stl.extents)
    scale = min((1.0, 10.0, 0.1), key=lambda k: abs(np.log(ext_s * k / ext_a)).sum())
    S = np.eye(4)
    S[:3, :3] *= scale
    step = step.copy()
    step.apply_transform(S)
    a_pts = stl.sample(20000)
    s_pts = step.sample(4000)
    tree = cKDTree(a_pts)
    best = None
    for R in rotations():
        p = s_pts @ R.T
        t = stl.bounds.mean(0) - (np.vstack([p.min(0), p.max(0)])).mean(0)
        d = deviation(p + t, tree)
        if best is None or d < best[0]:
            M = np.eye(4)
            M[:3, :3] = R
            M[:3, 3] = t
            best = (d, M)
    M, _, _ = trimesh.registration.icp(s_pts, a_pts, initial=best[1], max_iterations=60,
                                       reflection=False, translation=True, scale=False)
    # final check against the real surface (sample spacing would inflate the KD-tree distance)
    chk = trimesh.transform_points(s_pts[::4], M)
    d = float(np.abs(trimesh.proximity.signed_distance(stl, chk)).mean())
    return M @ S, d


def main():
    mods = json.loads(MODS.read_text(encoding="utf-8"))
    bad = 0
    for code, m in mods.items():
        src = STEP_STL / f"{code}.stl"
        if not m.get("step") or not src.exists():
            print(f"{code:4s} missing {src.relative_to(ROOT)} (run CyberBrickStepExport in Fusion)")
            continue
        T, dev = align(trimesh.load_mesh(src), trimesh.load_mesh(ROOT / m["stl"]))
        B = np.array(m["stl_to_board"]) @ T
        ok = dev <= MAX_DEV
        bad += not ok
        if ok:
            m["step_to_board"] = [[round(float(v), 6) for v in row] for row in B]
        else:
            m.pop("step_to_board", None)
        print(f"{code:4s} deviation of STEP from STL {dev:.3f} mm {'yes' if ok else 'NO, left out'}")
    MODS.write_text(json.dumps(mods, indent=1, ensure_ascii=False), encoding="utf-8")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
