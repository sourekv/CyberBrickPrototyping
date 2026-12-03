"""Analysis of the battery bed in the MalcTheOracle reference board (resources/OneButtonRocker_3mf):
depth map from the top and section profiles through the deepest pocket.
Output: previews/battery_reference.png + printout."""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
OBJ = sorted((ROOT / "resources" / "OneButtonRocker_3mf" / "3D" / "Objects").glob("*.model"))
text = OBJ[0].read_text(encoding="utf-8")
v = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', text), float)
f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', text), int)
m = trimesh.Trimesh(v, f, process=False)
lo, hi = m.bounds
print("size", (hi - lo).round(2))
# depth map: first hit from above
xs = np.arange(lo[0] + 0.25, hi[0], 0.5)
ys = np.arange(lo[1] + 0.25, hi[1], 0.5)
X, Y = np.meshgrid(xs, ys)
orig = np.c_[X.ravel(), Y.ravel(), np.full(X.size, hi[2] + 1)]
loc, idx, _ = m.ray.intersects_location(orig, np.tile([0, 0, -1], (len(orig), 1)), multiple_hits=False)
Z = np.full(X.size, np.nan)
Z[idx] = loc[:, 2]
Z = Z.reshape(X.shape)
fig, axs = plt.subplots(1, 3, figsize=(18, 6))
im = axs[0].pcolormesh(X, Y, Z, shading="auto")
fig.colorbar(im, ax=axs[0])
axs[0].set_aspect("equal")
axs[0].set_title("surface height from the top")
# deepest pocket region: z below 40 % of the height
deep = Z < lo[2] + 0.4 * (hi[2] - lo[2])
yy, xx = np.where(deep)
if len(xx):
    cx, cy = xs[xx].mean(), ys[yy].mean()
    print("deep pocket: x", xs[xx].min(), "..", xs[xx].max(), " y", ys[yy].min(), "..", ys[yy].max(),
          " lowest z", np.nanmin(Z[deep]).round(2))
    for ax, axis, val in ((axs[1], 0, cx), (axs[2], 1, cy)):
        n = np.eye(3)[axis]
        sec = m.section(plane_origin=n * val, plane_normal=n)
        oth = [1, 2] if axis == 0 else [0, 2]
        for d in sec.discrete:
            d = np.asarray(d)
            ax.plot(d[:, oth[0]], d[:, oth[1]], "k-", lw=0.8)
        ax.set_aspect("equal")
        ax.set_title(f"section {'xy'[axis]} = {val:.1f}")
fig.tight_layout()
fig.savefig(ROOT / "previews" / "battery_reference.png", dpi=80)
print("done")

# profile of the battery bed across Y at several X (surface height from above)
print("battery bed profile (y: z) at x = -20, 0, 20")
for xv in (-20.0, 0.0, 20.0):
    i = np.argmin(np.abs(xs - xv))
    row = [(round(ys[j], 1), round(Z[j, i], 2)) for j in range(len(ys)) if -50 <= ys[j] <= -17]
    print(f" x={xv}:", " ".join(f"{y}:{z}" for y, z in row[::2]))
print("bed length along x at y = -35:")
j = np.argmin(np.abs(ys + 35))
row = [(round(xs[i], 1), round(Z[j, i], 2)) for i in range(len(xs)) if -32 <= xs[i] <= 32]
print(" ", " ".join(f"{x}:{z}" for x, z in row[::2]))
