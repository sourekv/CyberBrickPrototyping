"""Products of the project for the scripts in scripts/: folder of the Fusion script, name of the main
part, and loading of the product's layout.py with the shared module data (fusion/common/modules).

Use in a script:
    from product import load
    P = load(sys.argv)        # first argument "remote" (default) or another product; removed from argv
    P.L, P.mods, P.slot, P.board
"""
import importlib.util
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT / "fusion" / "common"
MOD_DIR = COMMON / "modules"

PRODUCTS = {
    "remote": {"script": "CyberBrickRemote", "board": "Remote_board", "slot": "slot.json"},
    "receiver": {"script": "CyberBrickReceiver", "board": "Receiver_board", "slot": None},
}


def load(argv=None, name=None):
    """Load a product's layout.py (as module "layout_<product>") and the shared module data."""
    if name is None:
        name = "remote"
        if argv and len(argv) > 1 and argv[1] in PRODUCTS:
            name = argv.pop(1)
    info = PRODUCTS[name]
    if str(COMMON) not in sys.path:
        sys.path.insert(0, str(COMMON))
    folder = ROOT / "fusion" / info["script"]
    spec = importlib.util.spec_from_file_location(f"layout_{name}", folder / "layout.py")
    L = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L)
    mods = json.loads((MOD_DIR / "modules.json").read_text(encoding="utf-8"))
    if hasattr(L, "extra_mods"):            # product's own parts (sound module shield, speaker box)
        mods.update(L.extra_mods())
    slot = json.loads((MOD_DIR / info["slot"]).read_text(encoding="utf-8")) if info.get("slot") else None
    return types.SimpleNamespace(name=name, L=L, mods=mods, slot=slot, folder=folder, board=info["board"],
                                 root=ROOT, mod_dir=MOD_DIR)
