"""Prejmenovani slozek Fusion skriptu na PascalCase bez podtrzitka, jako nazvy projektu
(CyberBrickPrototyping, CyberBrickSound): fusion/CyberBrick_Remote -> fusion/CyberBrickRemote atd.
Fusion chce soubor skriptu (.py, .manifest) se stejnym nazvem jako slozka, proto se prejmenuji i ty.

Kroky: git mv slozek a souboru, nahrada nazvu v souborech v gitu. Radky o drivejsim presunu
projektu (odpojeni stare cesty ve Fusion) a skript rename_project.ps1 zustavaji, popisuji historii.
Pouziti: python scripts/rename_script_folders.py   (z korene projektu; podruhe uz nic nedela)
Potom ve Fusion: Scripts and Add-Ins, odebrat stare polozky a pridat slozky znovu."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {"CyberBrick_Remote": "CyberBrickRemote", "CyberBrick_Receiver": "CyberBrickReceiver",
         "CyberBrick_StepExport": "CyberBrickStepExport"}
SKIP_FILES = {"scripts/rename_project.ps1", "scripts/rename_script_folders.py"}
SKIP_LINES = ("odpojit", "unlink")          # history of the earlier project move


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def move():
    for old, new in NAMES.items():
        d = ROOT / "fusion" / old
        if not d.exists():
            continue
        for ext in (".py", ".manifest"):
            if (d / (old + ext)).exists():
                git("mv", f"fusion/{old}/{old}{ext}", f"fusion/{old}/{new}{ext}")
        git("mv", f"fusion/{old}", f"fusion/{new}")
        print(f"fusion/{old} -> fusion/{new}")


def text():
    for f in git("ls-files").splitlines():
        if f in SKIP_FILES or not f.endswith((".py", ".md", ".ps1", ".json", ".manifest", ".txt")):
            continue
        p = ROOT / f
        t = p.read_bytes().decode("utf-8")          # keep the line endings as they are
        lines = t.split("\n")
        out = []
        for ln in lines:
            if not any(s in ln for s in SKIP_LINES):
                for old, new in NAMES.items():
                    ln = ln.replace(old, new)
            out.append(ln)
        nt = "\n".join(out)
        if nt != t:
            p.write_text(nt, encoding="utf-8", newline="")
            print("upraveno", f)


if __name__ == "__main__":
    move()
    text()
