"""Record of the Fusion API calls without Fusion: runs the generation of a product against a fake
adsk module that only records the calls (method name and arguments, numbers rounded to 1e-6). Two
records, before and after a code change, are then compared: equal records = Fusion builds the same
bodies.

Usage: python scripts/trace_fusion.py [remote|receiver] output.txt
Assemblies: the default values and a few others (see CONFIGS). The fake adsk returns no edges or
faces, so the choice of edges for fillets and chamfers does not show here (only the STL from Fusion
compares that)."""
import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from product import PRODUCTS  # noqa: E402

LOG = []


def fmt(v):
    if isinstance(v, Rec):
        return "<" + v._n + ">"
    if isinstance(v, bool) or v is None:
        return repr(v)
    if isinstance(v, (int, float)):
        r = round(float(v), 6)
        return repr(0.0 if r == 0 else r)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(fmt(x) for x in v) + "]"
    if isinstance(v, str):
        # file paths differ when files move: keep only the file name
        is_path = not any(c.isspace() for c in v) and ("/" in v or "\\" in v)
        return repr(v.replace("\\", "/").rsplit("/", 1)[-1]) if is_path else repr(v)
    return type(v).__name__


class Rec:
    """Any attribute or call gives another Rec; calls are logged."""

    def __init__(self, n, *_):         # *_: used as a base class (event handlers)
        self._n = n if isinstance(n, str) else "handler"

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        return Rec(k)

    def __setattr__(self, k, v):
        if k == "_n":
            object.__setattr__(self, k, v)
        else:
            LOG.append(f"  set {self._n}.{k} = {fmt(v)}")

    def __call__(self, *a, **kw):
        LOG.append(f"  {self._n}({', '.join([fmt(x) for x in a] + [f'{k}={fmt(v)}' for k, v in kw.items()])})")
        return Rec(self._n + "()")

    def __iter__(self):
        return iter([])

    def __index__(self):
        return 1

    def __bool__(self):
        return True

    def __lt__(self, o):
        return False
    __gt__ = __le__ = __ge__ = __lt__


def fake_adsk():
    adsk = types.ModuleType("adsk")
    for sub in ("core", "fusion"):
        m = types.ModuleType("adsk." + sub)
        m.__getattr__ = lambda k, sub=sub: Rec(f"{sub}.{k}")
        setattr(adsk, sub, m)
        sys.modules["adsk." + sub] = m
    adsk.doEvents = lambda: None
    adsk.terminate = lambda: None
    adsk.autoTerminate = lambda v: None
    sys.modules["adsk"] = adsk


CONFIGS = {
    "remote": [
        ("default", {}),
        ("2x 14500, TestPiece 2", {"BatteryLeft": 1, "BatteryRight": 1, "TestPiece": 2}),
        ("CableGap 0, AAA left", {"CableGap": 0.0, "BatteryLeft": 2, "BatteryRight": 0}),
        ("2 x 3, no channels, envelope", {"SlotColumns": 2, "SlotRows": 3, "Passages": 0, "RectOutline": 0,
                                       "Strap": 0, "ShowModules": 0}),
    ],
    "receiver": [
        ("default", {}),
        ("no sound module, 4 servos, no test pieces, test discs",
         {"SoundModules": 0, "Servos": 4, "TestPiece": 0, "DiscHoleTest": 1}),
        ("2 receivers, 2 sound modules, 2x 14500, 6 servos",
         {"Receivers": 2, "SoundModules": 2, "Battery": 1, "Battery2": 1, "Servos": 6}),
        ("14500 and AAA, 2 receivers without sound, 5 servos",
         {"Receivers": 2, "SoundModules": 0, "Battery": 1, "Battery2": 2, "Servos": 5}),
        ("2 sound modules, no mark",
         {"SoundModules": 2, "DiscMark": 0, "ShowModules": 0}),
        ("AAA, 15 ml, 4 LEDs, no rim and strap",
         {"Battery": 2, "SpeakerBox": 15, "LedsPerHub": 4, "RimHeight": 0.0, "Strap": 0}),
    ],
}


def main():
    args = sys.argv[1:]
    prod = args.pop(0) if args and args[0] in PRODUCTS else "remote"
    out = Path(args[0]) if args else None
    fake_adsk()
    folder = ROOT / "fusion" / PRODUCTS[prod]["script"]
    spec = importlib.util.spec_from_file_location("traced_script", folder / (PRODUCTS[prod]["script"] + ".py"))
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    for name, over in CONFIGS[prod]:
        LOG.append(f"=== {name}")
        for m in (S, getattr(S, "F", None)):        # the product script and fusion/common/cb_fusion
            if m is not None:
                m.app = Rec("app")
                m.ui = Rec("ui")
        Lm = S.L
        vals = Lm.defaults()
        vals.update(over)
        S.generate(vals)
    text = "\n".join(LOG) + "\n"
    errs = [ln for ln in LOG if "messageBox('Error:" in ln]
    if out:
        out.write_text(text, encoding="utf-8")
    print(f"{prod}: {len(LOG)} record lines, errors {len(errs)}" + (f" -> {out}" if out else ""))
    for e in errs:
        print(e[:2000])
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
