"""Comparison of two Fusion exports (STL): size, volume and the largest distance of the surface of
one part from the other (points on the surface of both meshes, both ways). Equal parts = deviation
under MAX_DEV.

Usage: python scripts/compare_stl.py old.stl new.stl"""
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

MAX_DEV = 0.01          # mm
SAMPLES = 200000


def surface_points(m):
    pts, _ = trimesh.sample.sample_surface_even(m, SAMPLES, seed=1)
    return np.vstack([pts, m.vertices])


def main():
    a, b = (trimesh.load_mesh(Path(f)) for f in sys.argv[1:3])
    for name, m in (("A", a), ("B", b)):
        size = m.bounds[1] - m.bounds[0]
        print(f"{name}: {size[0]:.3f} x {size[1]:.3f} x {size[2]:.3f} mm, volume {m.volume / 1000:.4f} cm3, "
              f"watertight {'yes' if m.is_watertight else 'no'}")
    shift = a.bounds[0] - b.bounds[0]
    if np.abs(shift).max() > 1e-6:
        print(f"shift B by {shift.round(3)} mm (other origin)")
        b = b.copy()
        b.apply_translation(shift)
    pa, pb = surface_points(a), surface_points(b)
    # distance of the sampled points of one mesh to the surface of the other
    dev = max(float(np.abs(trimesh.proximity.signed_distance(b, pa[::4])).max()),
              float(np.abs(trimesh.proximity.signed_distance(a, pb[::4])).max()))
    near = max(float(cKDTree(pb).query(pa)[0].max()), float(cKDTree(pa).query(pb)[0].max()))
    print(f"largest surface deviation {dev:.4f} mm (nearest sample {near:.3f} mm), "
          f"volume difference {abs(a.volume - b.volume):.3f} mm3")
    same = dev < MAX_DEV
    print("EQUAL" if same else "DIFFERENT")
    sys.exit(0 if same else 1)


if __name__ == "__main__":
    main()
