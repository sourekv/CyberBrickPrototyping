"""Vyrobky projektu pro skripty v scripts/: slozka Fusion skriptu, nazev hlavniho dilu a nacteni
layout.py vyrobku se spolecnymi daty modulu (fusion/common/moduly).

Pouziti ve skriptu:
    from product import load
    P = load(sys.argv)        # prvni argument "remote" (vychozi) nebo dalsi vyrobek; odebere ho z argv
    P.L, P.mods, P.slot, P.board
"""
import importlib.util
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT / "fusion" / "common"
MOD_DIR = COMMON / "moduly"

PRODUCTS = {
    "remote": {"script": "CyberBrick_Remote", "board": "Deska_ovladace", "slot": "pozice.json"},
    "receiver": {"script": "CyberBrick_Receiver", "board": "Deska_prijimace", "slot": None},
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
    mods = json.loads((MOD_DIR / "moduly.json").read_text(encoding="utf-8"))
    if hasattr(L, "extra_mods"):            # product's own parts (sound module shield, speaker box)
        mods.update(L.extra_mods())
    slot = json.loads((MOD_DIR / info["slot"]).read_text(encoding="utf-8")) if info.get("slot") else None
    return types.SimpleNamespace(name=name, L=L, mods=mods, slot=slot, folder=folder, board=info["board"],
                                 root=ROOT, mod_dir=MOD_DIR)
