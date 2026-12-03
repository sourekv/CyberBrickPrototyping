"""Prints the number of vertices / triangles and the size of the mesh of a 3MF object model."""
import re
import sys

text = open(sys.argv[1], encoding="utf-8").read()
verts = [tuple(map(float, m)) for m in re.findall(
    r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', text)]
print(len(verts), "vertices,", text.count("<triangle"), "triangles")
for i, axis in enumerate("xyz"):
    lo = min(p[i] for p in verts)
    hi = max(p[i] for p in verts)
    print(f"{axis}: {lo:.2f} .. {hi:.2f}  ({hi - lo:.2f} mm)")
