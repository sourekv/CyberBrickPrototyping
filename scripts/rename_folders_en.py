r"""Rename the Czech folder names to English in all files tracked by git (2026-12-01):
podklady -> resources, nahledy -> previews, fusion/common/moduly -> fusion/common/modules.
Only path forms are replaced (name followed by / or \, or quoted alone), not Czech words in prose.
The folders themselves are moved before running this (mv, so the ignored local files move too)."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"podklady": "resources", "nahledy": "previews", "moduly": "modules"}
PAT = re.compile(r"""(?<![\w.])(podklady|nahledy|moduly)(?=[/\\])|(?<=["'])(podklady|nahledy|moduly)(?=["'])""")

files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
for f in files:
    p = ROOT / f
    if not f or p.suffix.lower() in (".png",) or not p.exists() or f.endswith("rename_folders_en.py"):
        continue
    t = p.read_bytes().decode("utf-8")
    n = PAT.sub(lambda m: NAMES[m.group(1) or m.group(2)], t)
    if n != t:
        p.write_bytes(n.encode("utf-8"))
        print(f, len(PAT.findall(t)))
