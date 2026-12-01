"""
CyberBrick Prototyping - receiver board, Fusion script.

Printable board for the receiver side of CyberBrick: the receiver XA003 + XA004, the sound module
(its own receiver and the shield), the speaker box, servos 9g, motors 030 and LED hubs. The layout
(rows, sizes, parameters) is in layout.py, shared with scripts/preview_layout.py receiver.

This version builds:
  - the board outline with the receiver positions: the receiver (and the shield of the sound
    module, same outline and holes) lies on four corner posts CableGap above the top face, the
    cable runs under it, the XA003 core hangs into a cavity in the board; screw holes in the posts;
  - test pieces (TestPiece): one receiver position, and three discs for the motor shaft with the
    hole DiscHole -0.1 / 0 / +0.1 mm, marked by 1 / 2 / 3 bumps near the rim.
The beds of the battery, speaker box, servos, motors and LEDs come in the next version; the
sample fitting shows only the receivers.

The script opens a settings window filled with the active design's User Parameters (or the
defaults from layout.py); Vygenerovat builds a fresh design that stores the values as User
Parameters again. Shared code in fusion/common (cb_geometry.py, cb_fusion.py, moduly/).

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
    spec = importlib.util.spec_from_file_location("layout_receiver", os.path.join(HERE, "layout.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules["layout_receiver"] = m
    spec.loader.exec_module(m)
    return m


L = load_layout()

VERSION = "2026-12 a (pozice prijimace, zkusebni kotouce)"
CMD_ID = "CyberBrickReceiverSetup"
EVENT_ID = "CyberBrickReceiverGenerate"
app = None
ui = None


def load_mods():
    mods, _ = F.load_modules(None)
    mods.update(L.extra_mods())
    return mods


def receiver_beds(comp, body, mods, placed, p, warn):
    """Receiver positions (RX and SND): cavity for the XA003 core, corner posts up to the seat,
    screw holes in the posts."""
    beds = [L.receiver_bed(q, mods, p) for q in placed if q["code"] in L.PCB_CODES]
    if not beds:
        return
    H = p["BoardThickness"]
    if beds[0]["short"] > 0.01:
        warn.append(f"Pozice prijimace: dutine chybi {beds[0]['short']:.1f} mm (zvys BoardThickness nebo CableGap)")
    depth = beds[0]["depth"]
    if depth > 0:
        sk = F.Sk(comp, H, "Dutiny_prijimacu")
        for b in beds:
            sk.rect(*b["cavity"])
        sk.done()
        F.extrude(comp, sk.profiles(), -depth, F.CUT, body, "Dutiny_prijimacu")
    sk = F.Sk(comp, H - depth, "Sloupky_prijimacu")
    for b in beds:
        for (x, y), r in zip(b["posts"], b["post_corners"]):
            sk.circle(x, y, b["post_r"])
            sk.rect(*r)
    sk.done()
    F.extrude(comp, sk.profiles(), depth + p["CableGap"], F.JOIN, body, "Sloupky_prijimacu")
    F.screw_holes(comp, body, beds[0]["seat"], [h for b in beds for h in b["holes"]], p, "Diry_prijimacu")


def build_board(comp, mods, placed, poly, p, warn, name="Deska"):
    body = F.board_body(comp, poly, p, warn, name)
    receiver_beds(comp, body, mods, placed, p, warn)
    return body


def build_disc(comp, x, y, hole, marks, p, name):
    """Disc for the motor shaft, printed flat: the disc with the spiral slots and the rim notch,
    the hub on top, the hole through both, marks (bumps) near the rim."""
    d = L.disc_shapes(p)
    t = p["DiscThickness"]
    outline = d["outline"]
    if abs(outline[0][0] - outline[-1][0]) + abs(outline[0][1] - outline[-1][1]) < 1e-6:
        outline = outline[:-1]               # closed by the polygon itself
    sk = F.Sk(comp, 0.0, name)
    sk.polygon([(x + a, y + b) for a, b in outline])
    sk.done()
    f = F.extrude(comp, sk.profiles(), t, F.NEW, name=name)
    body = f.bodies.item(0)
    body.name = name
    if d["slots"]:
        sk = F.Sk(comp, 0.0, name + "_prorezy")
        for s in d["slots"]:
            sk.polygon([(x + a, y + b) for a, b in s])
        sk.done()
        F.extrude(comp, sk.profiles(), t, F.CUT, body, name + "_prorezy")
    sk = F.Sk(comp, t, name + "_naboj")
    sk.circle(x, y, d["hub"] / 2)
    sk.done()
    F.extrude(comp, sk.profiles(), p["DiscHubLength"], F.JOIN, body, name + "_naboj")
    if marks:
        sk = F.Sk(comp, t, name + "_znacky")
        for a, b in marks:
            sk.circle(x + a, y + b, 0.5)
        sk.done()
        F.extrude(comp, sk.profiles(), 0.6, F.JOIN, body, name + "_znacky")
    sk = F.Sk(comp, 0.0, name + "_dira")
    sk.circle(x, y, hole / 2)
    sk.done()
    F.extrude(comp, sk.profiles(), t + p["DiscHubLength"], F.CUT, body, name + "_dira")
    return body


def add_preview(design, root, mods, placed, p, warn):
    holder = F.preview_holder(design, root, warn)
    cache = {}
    for q in placed:
        if q["code"] == "RX":
            F.place_part(design, holder, mods, "RX", cache, q["x"], q["y"], p["BoardThickness"] + p["CableGap"],
                         False, False, [], warn)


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
        F.start_command(CMD_ID, EVENT_ID, "Deska přijímače CyberBrick", "Nastavení desky a zkušebních dílů",
                        L, VERSION, generate)
    except Exception:
        ui.messageBox("Chyba:\n{}".format(traceback.format_exc()))


def generate(vals):
    try:
        mods = load_mods()
        placed, poly = L.layout(mods, vals)
        warn = []

        design = F.new_design()
        F.write_params(design, L, vals)
        root = design.rootComponent

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        board = occ.component
        board.name = "Deska_prijimace"
        build_board(board, mods, placed, poly, vals, warn)
        if int(round(vals["ShowModules"])) == 1:
            add_preview(design, root, mods, placed, vals, warn)

        # test pieces in a column to the right of the board, bottoms aligned to its bottom edge
        test_info = ""
        x_left = max(x for x, _ in poly) + 20.0
        y_next = min(y for _, y in poly)
        for code in L.test_pieces(mods, vals):
            name = "Zkusebni_dil_" + L.TEST_NAMES[code]
            tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            tocc.component.name = name
            if code == "DISC":
                R = vals["DiscDiameter"] / 2
                holes = L.disc_hole_steps(vals)
                for i, h in enumerate(holes):
                    build_disc(tocc.component, x_left + R + i * (2 * R + 6.0), y_next + R, h,
                               L.disc_marks(i + 1, vals), vals, f"Kotouc_{i + 1}_dira_{h:g}")
                y_next += 2 * R + 10.0
                test_info += (f"{name}: {len(holes)} kotouce {2 * R:g} mm, dira "
                              + ", ".join(f"{h:g} mm ({i + 1} {'znacka' if i == 0 else 'znacky'})"
                                          for i, h in enumerate(holes)) + ".\n")
                continue
            tp, tpoly = L.layout(mods, vals, code)
            dx = x_left - min(x for x, _ in tpoly)
            dy = y_next - min(y for _, y in tpoly)
            tp = [dict(q, x=q["x"] + dx, y=q["y"] + dy) for q in tp]
            tpoly = [(x + dx, y + dy) for x, y in tpoly]
            y_next = max(y for _, y in tpoly) + 10.0
            build_board(tocc.component, mods, tp, tpoly, vals, warn, name)
            txs = [x for x, _ in tpoly]
            tys = [y for _, y in tpoly]
            test_info += f"{name}: {max(txs) - min(txs):.1f} x {max(tys) - min(tys):.1f} mm.\n"

        app.activeViewport.fit()
        xs = [x for x, _ in poly]
        ys = [y for _, y in poly]
        n_rx = sum(1 for q in placed if q["code"] in L.PCB_CODES)
        bed = next((L.receiver_bed(q, mods, vals) for q in placed if q["code"] in L.PCB_CODES), None)
        msg = (f"Verze skriptu: {VERSION}\n"
               f"Deska prijimace: {max(xs) - min(xs):.1f} x {max(ys) - min(ys):.1f} x {vals['BoardThickness']:g} mm, "
               f"pozic prijimace {n_rx}"
               + (f" (deska prijimace na sloupcich {bed['seat']:g} mm nad spodkem, dutina {bed['depth']:.1f} mm)" if bed else "")
               + f".\n{test_info}\n"
               "Tato verze stavi obrys desky a pozice prijimace; luzka baterie, ozvucnice, serv, motoru a LED "
               "prijdou v dalsi verzi.\n\n"
               "Zmena: skript spustit znovu, okno nabidne hodnoty aktivniho designu.\n"
               "Tisk: pravy klik na teleso Deska nebo Zkusebni_dil_... > Save As Mesh (Ukazka_osazeni je jen nahled). "
               "Kotouce tisknout naplocho, naboj nahoru.")
        if warn:
            msg += "\n\nPOZOR:\n" + "\n".join(warn)
        ui.messageBox(msg)
    except Exception:
        if ui:
            ui.messageBox("Chyba:\n{}".format(traceback.format_exc()))
