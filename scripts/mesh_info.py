"""Vypise pocet vrcholu/trojuhelniku a rozmery meshe z 3MF object modelu."""
import re
import sys

text = open(sys.argv[1], encoding="utf-8").read()
verts = [tuple(map(float, m)) for m in re.findall(
    r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', text)]
print(len(verts), "vrcholu,", text.count("<triangle"), "trojuhelniku")
for i, axis in enumerate("xyz"):
    lo = min(p[i] for p in verts)
    hi = max(p[i] for p in verts)
    print(f"{axis}: {lo:.2f} .. {hi:.2f}  ({hi - lo:.2f} mm)")
