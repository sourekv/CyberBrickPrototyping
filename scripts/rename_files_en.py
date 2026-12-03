"""Rename the files with Czech names to English (2026-12-03) and update every reference in the
tracked text files. Tracked files are moved with git mv, local files (meshes, the verification
folder) are renamed in place. The older rename_* scripts keep the old names they record.
Run once from any folder; it skips what is already renamed."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FILES = {   # old path: new path, relative to the project folder
    "fusion/common/modules/moduly.json": "fusion/common/modules/modules.json",
    "fusion/common/modules/pozice.json": "fusion/common/modules/slot.json",
    "previews/diry_zkusebnich_dilu.png": "previews/test_piece_holes.png",
    "previews/jednotna_pozice.png": "previews/common_slot.png",
    "previews/kotouc_motoru.png": "previews/motor_disc.png",
    "previews/luzko_baterie.png": "previews/battery_bed.png",
    "previews/moduly.png": "previews/modules.png",
    "previews/moznosti_sloupku.png": "previews/boss_options.png",
    "previews/pojeti_desky.png": "previews/board_concepts.png",
    "previews/pozice_sloupky.png": "previews/slot_posts.png",
    "previews/ref_baterie.png": "previews/battery_reference.png",
    "previews/rozlozeni.png": "previews/layout_remote.png",
    "previews/rozlozeni_prijimac.png": "previews/layout_receiver.png",
    "previews/vlozky.png": "previews/inserts.png",
    "previews/zaobleni_luzek.png": "previews/bed_corners.png",
    "resources/jednotna_pozice_0.json": "resources/common_slot_0.json",
    "resources/jednotna_pozice_1.json": "resources/common_slot_1.json",
    "resources/pcb_analyza.json": "resources/pcb_analysis.json",
    # local only (gitignored)
    "fusion/common/modules/MOT_stoji.stl": "fusion/common/modules/MOT_standing.stl",
    "fusion/common/modules/SRV_paka_rovna.stl": "fusion/common/modules/SRV_horn_straight.stl",
    "fusion/common/modules/SRV_paka_krizova.stl": "fusion/common/modules/SRV_horn_cross.stl",
    "fusion/common/modules/SRV_paka_jednostranna.stl": "fusion/common/modules/SRV_horn_single.stl",
    "overeni": "verification",
}

TEXT = [   # longest first where one contains another
    ("jednotna_pozice", "common_slot"), ("pozice_sloupky", "slot_posts"),
    ("rozlozeni_prijimac", "layout_receiver"), ("rozlozeni.png", "layout_remote.png"),
    ("pozice.json", "slot.json"), ("moduly.json", "modules.json"), ("moduly.png", "modules.png"),
    ("diry_zkusebnich_dilu", "test_piece_holes"), ("kotouc_motoru", "motor_disc"),
    ("luzko_baterie", "battery_bed"), ("moznosti_sloupku", "boss_options"),
    ("pojeti_desky", "board_concepts"), ("ref_baterie", "battery_reference"),
    ("vlozky.png", "inserts.png"), ("zaobleni_luzek", "bed_corners"), ("pcb_analyza", "pcb_analysis"),
    ("MOT_stoji", "MOT_standing"), ("SRV_paka_rovna", "SRV_horn_straight"),
    ("SRV_paka_krizova", "SRV_horn_cross"), ("SRV_paka_jednostranna", "SRV_horn_single"),
    ("overeni/", "verification/"),
]
SKIP = {"scripts/rename_files_en.py", "scripts/rename_folders_en.py", "scripts/rename_project.ps1",
        "scripts/rename_script_folders.py", "scripts/rename_sound_project.py",
        "scripts/rename_design_names_en.py"}
TEXT_EXT = {".py", ".ps1", ".md", ".json", ".manifest", ".gitignore", ""}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


tracked = set(git("ls-files").split("\n"))
for old, new in FILES.items():
    src, dst = ROOT / old, ROOT / new
    if not src.exists():
        continue
    if old in tracked:
        git("mv", old, new)
    else:
        src.rename(dst)
    print("renamed", old, "->", new)

for f in git("ls-files").split("\n"):
    p = ROOT / f
    if not f or f in SKIP or p.suffix.lower() not in TEXT_EXT or not p.is_file():
        continue
    t = p.read_bytes().decode("utf-8")
    old = t
    for a, b in TEXT:
        t = t.replace(a, b)
    if t != old:
        p.write_bytes(t.encode("utf-8"))
        print("updated", f)
