"""Preview of the modules in the board frame: view from the top (XY) and the front (XZ), PCB outline
and holes. Output: previews/modules.png"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "fusion" / "common" / "modules"
data = json.loads((MOD / "modules.json").read_text(encoding="utf-8"))

fig, axs = plt.subplots(2, len(data), figsize=(3.2 * len(data), 6.5))
for i, (code, d) in enumerate(data.items()):
    m = trimesh.load_mesh(MOD / d["preview"])
    for row, (a, b) in enumerate([(0, 1), (0, 2)]):
        ax = axs[row, i]
        tri = m.vertices[m.faces][:, :, [a, b]]
        ax.add_collection(PolyCollection(tri, facecolor="0.6", edgecolor="none", alpha=0.25))
        w, h = d["w"], d["h"]
        if row == 0:
            ax.plot([-w / 2, w / 2, w / 2, -w / 2, -w / 2], [-h / 2, -h / 2, h / 2, h / 2, -h / 2], "r-")
            for x, y, dia in d["holes"]:
                ax.add_patch(plt.Circle((x, y), dia / 2, color="b", fill=False))
        else:
            ax.axhline(0, color="r")
        ax.autoscale()
        ax.set_aspect("equal")
        ax.set_title(f"{code} {'top' if row == 0 else 'front'}", fontsize=9)
out = ROOT / "previews" / "modules.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=90)
print(out)
