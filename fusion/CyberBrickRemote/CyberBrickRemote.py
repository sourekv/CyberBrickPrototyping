"""
CyberBrick Prototyping - remote control board, Fusion script.

Builds a printable base board for Bambu Lab CyberBrick modules: a grid of identical slots,
each of which takes any of the dual / single axis joystick XA011 / XA009, button XA008,
three-position rocker XA010 or the transmitter XA003 + XA005. Every module has its own offset
in the slot so that its mounting holes hit the common hole set. The slot is built like the
power switch bed: PCB recess and one continuous rounded cavity under it; the material left
around the cavity carries the screw holes. Cable passages are cut through the walls
between neighbouring slots and down to the battery and switch beds. The power switch XA007 and the battery (14500 7.4 V PC003 or the 3x AAA box
XA012) have their own beds.

The script opens a settings window filled with the active design's User Parameters (or the
defaults from layout.py); Vygenerovat builds a fresh design that stores the values as User
Parameters again, so running the script in it offers them for the next change.
The layout is in layout.py. Shared with the other products in fusion/common: the geometry
(cb_geometry.py), the Fusion building blocks and the settings window (cb_fusion.py), module
dimensions modules/moduly.json and the slot modules/pozice.json (made by scripts/prepare_modules.py
and scripts/prepare_slot.py from the official CyberBrick CAD files).

Frame: X = right, Y = away from the user, Z = up, bottom of the board at Z = 0.
"""
import adsk.core
import adsk.fusion
import importlib
import importlib.util
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.normpath(os.path.join(HERE, "..", "common"))
if COMMON not in sys.path:
    sys.path.insert(0, COMMON)
import cb_geometry as G     # noqa: E402
import cb_fusion as F       # noqa: E402


def load_layout():
    """This product's layout.py under its own module name (every product has a layout.py and
    Fusion runs all scripts in one Python)."""
    spec = importlib.util.spec_from_file_location("layout_remote", os.path.join(HERE, "layout.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules["layout_remote"] = m
    spec.loader.exec_module(m)
    return m


L = load_layout()

VERSION = "2026-12 a (shared code fusion/common; shape as z6)"
CMD_ID = "CyberBrickRemoteSetup"
EVENT_ID = "CyberBrickRemoteGenerate"
app = None
ui = None


def legacy_params(up, vals):
    """Older designs: BatteryType (left) and BatteryType2 (right, 0 = none or, with BatteryCount,
    0 = same type) instead of BatteryLeft and BatteryRight."""
    old = {k: int(round(up.itemByName(k).value)) for k in ("BatteryCount", "BatteryType", "BatteryType2")
           if up.itemByName(k)}
    if not up.itemByName("BatteryLeft") and "BatteryType" in old:
        t1, t2 = old["BatteryType"], old.get("BatteryType2", 0)
        if "BatteryCount" in old:
            n = old["BatteryCount"]
            t1, t2 = (t1 if n >= 1 else 0), ((t2 or t1) if n >= 2 else 0)
        vals["BatteryLeft"], vals["BatteryRight"] = t1, t2


def build_board(comp, mods, slot, placed, poly, p, warn, name="Deska"):
    body = F.board_body(comp, poly, p, warn, name)
    F.slot_beds(comp, body, mods, slot, placed, p, warn)
    F.switch_beds(comp, body, mods, slot, [q for q in placed if q["code"] == "SW"], p, warn)
    F.battery_beds(comp, body, mods, placed, p, warn)
    F.cable_channels(comp, body, placed, mods, slot, p)
    return body


def add_preview(design, root, mods, slot, placed, p, warn):
    holder = F.preview_holder(design, root, warn)
    step_mode = int(round(p.get("ShowModules", 1))) == 2     # bodies from the STEP files
    no_step = []
    cache = {}
    H = p["BoardThickness"]
    for q in placed:
        code = q["code"]
        x, y = q["x"], q["y"]
        if code == "SLOT":
            i = q["index"]
            code = L.PREVIEW[i] if i < len(L.PREVIEW) else None
            if code is None:
                continue
            ox, oy = slot["place"][code]
            x, y = x + ox, y + oy
        if code in ("BAT", "AAA"):
            z = H - G.battery_depth(p)
        elif code == "SW":
            z = H - p["PcbRecess"]
        else:
            z = G.pcb_seat(p)                # slot modules lie on the posts
        F.place_part(design, holder, mods, code, cache, x, y, z, bool(q.get("flip")), step_mode, no_step, warn)
    F.step_warning(no_step, warn)


def run(context):
    """Opens the settings window (filled from the active design's parameters, else layout.py);
    Vygenerovat builds a new design with those values."""
    global app, ui, L
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        importlib.reload(G)
        importlib.reload(F)
        L = load_layout()
        F.app, F.ui = app, ui
        F.start_command(CMD_ID, EVENT_ID, "CyberBrick remote board", "Settings of the board and the test pieces",
                        L, VERSION, generate, legacy_params)
    except Exception:
        ui.messageBox("Error:\n{}".format(traceback.format_exc()))


def generate(vals):
    try:
        mods, slot = F.load_modules()
        placed, poly = L.layout(mods, slot, vals)
        warn = []

        design = F.new_design()
        F.write_params(design, L, vals)
        root = design.rootComponent

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        board = occ.component
        board.name = "Deska_ovladace"
        build_board(board, mods, slot, placed, poly, vals, warn)
        if int(round(vals["ShowModules"])) in (1, 2):
            add_preview(design, root, mods, slot, placed, vals, warn)
        test_info = ""
        # test pieces: one separate component and body for each part used on the board, in a
        # column to the right of the board (bottoms aligned to the board's bottom edge), same parameters
        x_left = max(x for x, _ in poly) + 20.0
        y_next = min(y for _, y in poly)
        for code in L.test_pieces(mods, slot, vals):
            tp, tpoly = L.layout(mods, slot, vals, code)
            dx = x_left - min(x for x, _ in tpoly)
            dy = y_next - min(y for _, y in tpoly)
            tp = [dict(q, x=q["x"] + dx, y=q["y"] + dy) for q in tp]
            tpoly = [(x + dx, y + dy) for x, y in tpoly]
            y_next = max(y for _, y in tpoly) + 10.0
            name = "Zkusebni_dil_" + L.TEST_NAMES[code]
            tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            tocc.component.name = name
            build_board(tocc.component, mods, slot, tp, tpoly, vals, warn, name)
            txs = [x for x, _ in tpoly]
            tys = [y for _, y in tpoly]
            test_info += f"{name}: {max(txs) - min(txs):.1f} x {max(tys) - min(tys):.1f} mm.\n"

        app.activeViewport.fit()
        xs = [x for x, _ in poly]
        ys = [y for _, y in poly]
        n_slots = sum(1 for q in placed if q["code"] == "SLOT")
        offs = "\n".join(f"  {mods[c]['label']}: centre offset {slot['place'][c][0]:+g} / {slot['place'][c][1]:+g} mm, "
                         f"holes {', '.join(f'({x:g}; {y:g})' for x, y in slot['uses'][c])}"
                         for c in L.SLOT_MODULES)
        msg = (f"Script version: {VERSION}\n"
               f"Remote board: {max(xs) - min(xs):.1f} x {max(ys) - min(ys):.1f} x {vals['BoardThickness']:g} mm"
               + (f" (with raised blocks {G.pcb_seat(vals):g} mm)" if G.post_height(vals) > 0 else "") + ", "
               f"slots {n_slots}.\n{test_info}\nEach slot takes a joystick, button, rocker or transmitter:\n{offs}\n\n"
               "To change: run the script again, the window offers the values of the active design.\n"
               "To print: right click the body Deska or Zkusebni_dil_... > Save As Mesh (Ukazka_osazeni is only a preview).")
        if warn:
            msg += "\n\nWARNING:\n" + "\n".join(warn)
        ui.messageBox(msg)
    except Exception:
        if ui:
            ui.messageBox("Error:\n{}".format(traceback.format_exc()))
