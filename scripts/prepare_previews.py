"""Prepares all meshes for the sample fitting (ShowModules 1), in the cloned repository or in the
unpacked package. The meshes are not shared because of their licences (see MANUAL_EN.md, chapter on the
meshes for the sample fitting), so everyone makes them from the original sources. Runs on Windows, macOS
and Linux with Python 3 and the packages in scripts/requirements.txt; git is not needed. It can be run
again; it downloads only what is missing.

  1. module CAD from Bambu (scripts/download_cad.py) and from it the module meshes and servo horns (scripts/prepare_modules.py)
  2. the sources of the sound module: the CyberBrickSound commit named in resources/sound/SOURCE.md
     (downloaded from GitHub to resources/sound/source/), so the meshes match the data in this project
  3. the ESP32-S3-Zero model from Waveshare (STEP)
  4. shield and speaker box meshes of the sound module (scripts/import_sound.py --meshes-only;
     the shield needs KiCad 8 or newer, without it the rest still works)

Usage (in the project folder):  python scripts/prepare_previews.py   (on macOS: python3)
"""
import re
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import download_cad  # noqa: E402
from import_sound import ZERO_STEP, ZERO_URL  # noqa: E402

SOUND_REPO = "https://github.com/sourekv/CyberBrickSound"
SOURCE_DIR = ROOT / "resources" / "sound" / "source"
FINISHED = ["fusion/common/modules/RX.stl", "fusion/common/modules/MOT_standing.stl",
            "fusion/common/modules/SRV_horn_straight.stl", "resources/sound/shield.stl",
            "resources/sound/speaker_box_30ml.stl", "resources/sound/speaker_box_cap.stl"]


def run(*args):
    subprocess.run(list(args), check=True)


def sound_sources():
    """Folder with the CyberBrickSound sources at the commit the data of this project were taken from."""
    text = (ROOT / "resources" / "sound" / "SOURCE.md").read_text(encoding="utf-8")
    commit = re.search(r"commit `([0-9a-f]{7,40})`", text).group(1)
    target = SOURCE_DIR / commit
    if not target.exists():
        z = SOURCE_DIR / f"{commit}.zip"
        print(f"  downloading CyberBrickSound {commit}")
        download_cad.download(f"{SOUND_REPO}/archive/{commit}.zip", z)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(target)
        z.unlink()
    else:
        print(f"  CyberBrickSound {commit} already downloaded")
    return next(p.parent.parent for p in target.glob("*/hardware/shield"))


def main():
    print("1/4 Module CAD from Bambu and module meshes")
    download_cad.main()
    run(sys.executable, str(HERE / "prepare_modules.py"))

    print("2/4 Sources of the sound module (CyberBrickSound)")
    sound = sound_sources()

    print("3/4 ESP32-S3-Zero model from Waveshare")
    if not ZERO_STEP.exists():
        download_cad.download(ZERO_URL, ZERO_STEP)
    else:
        print("  already downloaded")

    print("4/4 Shield and speaker box meshes of the sound module")
    run(sys.executable, str(HERE / "import_sound.py"), str(sound), "--meshes-only")

    missing = [f for f in FINISHED if not (ROOT / f).exists()]
    if missing:
        print("Missing: " + ", ".join(missing) + " (the shield is not made without KiCad, see the output above)")
        return 1
    print("Done: the meshes for the sample fitting are ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
