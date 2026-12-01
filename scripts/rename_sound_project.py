"""Sjednoti nazev projektu zvukoveho modulu na CyberBrickSound (jako CyberBrickPrototyping).

Kroky (kazdy jde spustit znovu, uz provedene se preskoci):
  text    nahradi cyberbrick_sound -> CyberBrickSound v textech obou projektu (odkazy na GitHub,
          GitHub Pages, cestu ../CyberBrickSound). Radky s vypisem firmwaru ("cyberbrick_sound
          engine_sets ...") zustanou, ten tiskne uz vydany firmware.
  folder  prejmenuje slozku ../cyberbrick_sound na ../CyberBrickSound, na stare misto da odkaz
          (junction) pro starsi konverzace a zkopiruje pamet Claude do slozky nove cesty.
          Spustit, az ve slozce nebezi jiny program (jinak je zamcena).

Repozitar na GitHubu se prejmenuje zvlast:
  gh repo rename CyberBrickSound -R sourekv/cyberbrick_sound --yes
  git -C ../CyberBrickSound remote set-url origin https://github.com/sourekv/CyberBrickSound.git

Pouziti: python scripts/rename_sound_project.py text|folder
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT.parent
OLD, NEW = "cyberbrick_sound", "CyberBrickSound"
TEXT = {".md", ".py", ".html", ".svg", ".manifest", ".txt", ".json", ".yml", ".ps1"}
KEEP = re.compile(r"cyberbrick_sound engine_sets")      # firmware boot line, already released


def sound_dir():
    for name in (NEW, OLD):
        p = PROJECTS / name
        if p.is_dir():
            return p
    sys.exit("Projekt zvukoveho modulu nenalezen")


def tracked(repo):
    out = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True, check=True)
    return [repo / f for f in out.stdout.splitlines()]


def text_step():
    files = [f for f in tracked(ROOT) if f.suffix.lower() in TEXT and f.name != Path(__file__).name]
    snd = sound_dir()
    files += [f for f in tracked(snd) if f.suffix.lower() in TEXT and "firmware" not in f.parts]
    for f in files:
        if not f.is_file():
            continue
        s = f.read_text(encoding="utf-8")
        lines = s.splitlines(keepends=True)
        new = "".join(l if KEEP.search(l) else l.replace(OLD, NEW) for l in lines)
        if new != s:
            f.write_text(new, encoding="utf-8", newline="")
            print(f"upraveno {f.relative_to(PROJECTS)}")


def mem_dir(path):
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(path)) / "memory"


def folder_step():
    old, new = PROJECTS / OLD, PROJECTS / NEW
    if not new.is_dir():
        if subprocess.run(["git", "-C", str(old), "status", "--porcelain"], capture_output=True,
                          text=True, check=True).stdout.strip():
            sys.exit("V projektu zvuku jsou neulozene zmeny, nejdriv commit")
        old.rename(new)
        print(f"slozka prejmenovana: {new}")
    if not old.exists():
        subprocess.run(["cmd", "/c", "mklink", "/J", str(old), str(new)], check=True, capture_output=True)
        print(f"odkaz {old} -> {new}")
    src, dst = mem_dir(old), mem_dir(new)
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
        print(f"pamet Claude zkopirovana do {dst}")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    {"text": text_step, "folder": folder_step}.get(step, lambda: sys.exit(__doc__))()
