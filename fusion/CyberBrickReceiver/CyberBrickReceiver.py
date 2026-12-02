"""
CyberBrick Prototyping - receiver board, Fusion script.

Printable board for the receiver side of CyberBrick: the receiver XA003 + XA004, the sound module
(its own receiver and the shield), the speaker box, servos 9g, motors 030 and LED hubs. The layout
(rows, sizes, parameters) is in layout.py, shared with scripts/preview_layout.py receiver.

The board (decided 2026-12-01): a thin base plate with a rim on top along the outline; all the
holders stand up from the plate (posts of the receivers and the switch, walls of the battery,
ring of the standing speaker box, servo blocks, motor towers or pedestals, pads of the LED hubs
and frames of the LEDs), so the cables lie on the plate by the shortest way. The shapes come from
L.holders(); this script only draws them. Next to the board exactly one disc for the shaft of
each motor; for the manufacturing tolerance of the shaft hole optionally three test discs
(DiscHoleTest) with the hole DiscHole - / 0 / + DiscHoleStep, marked by 1 / 2 / 3 bumps near the
rim. Test pieces (TestPiece): the receiver position, a servo block and a motor holder.

The script opens a settings window filled with the active design's User Parameters (or the
defaults from layout.py); Vygenerovat builds a fresh design that stores the values as User
Parameters again. Shared code in fusion/common (cb_geometry.py, cb_fusion.py, modules/).

Frame: X = right, Y = away from the user, Z = up, bottom of the board at Z = 0.
"""
import adsk.core
import adsk.fusion
import importlib
import importlib.util
import math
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

VERSION = "2026-12 b (thin plate with a rim, holders on the plate)"
CMD_ID = "CyberBrickReceiverSetup"
EVENT_ID = "CyberBrickReceiverGenerate"
app = None
ui = None


def load_mods():
    mods, _ = F.load_modules(None)
    mods.update(L.extra_mods())
    return mods


def draw(sk, shape):
    kind = shape[0]
    if kind == "rect":
        sk.rect(*shape[1:])
    elif kind == "circle":
        sk.circle(*shape[1:])
    elif kind == "path":
        sk.path(shape[1])
    else:
        sk.polygon(shape[1])


def grouped(items):
    """[(shape, z0, z1[, tag])] grouped by (z0, z1, tag): one sketch and one extrude per group (the
    tag keeps apart shapes that together would enclose an area). Returns [((z0, z1), shapes)]."""
    g = {}
    for shape, z0, z1, *tag in items:
        if z1 - z0 > 1e-6:
            g.setdefault((round(z0, 4), round(z1, 4), tag[0] if tag else ""), []).append(shape)
    return [((z0, z1), shapes) for (z0, z1, _), shapes in sorted(g.items())]


def holder_features(comp, body, mods, placed, p, warn):
    """Holders of all placed items (L.holders): joins, the trays of the remote, cuts and holes."""
    hs = [L.holders(q, mods, p) for q in placed]
    for i, ((z0, z1), shapes) in enumerate(grouped([j for h in hs for j in h["join"]])):
        sk = F.Sk(comp, z0, f"Drzaky_{i + 1}")
        for s in shapes:
            draw(sk, s)
        sk.done()
        F.extrude(comp, sk.profiles(), z1 - z0, F.JOIN, body, f"Drzaky_{i + 1}")
    # battery and switch tray blocks like the test pieces of the remote (rounded corners) and the
    # speaker ring: the top outer edge chamfered, the edges inside not (a body of its own,
    # chamfered, then joined to the board, the beds and the ring opening cut after that)
    for i, h in enumerate(hs):
        if "tray" in h:
            shape, z0, z1 = h["tray"]
            tag = ("Vanicka_vypinace" if "switch" in h else "Vanicka_baterie" if "battery" in h
                   else "Prstenec_ozvucnice")
            sk = F.Sk(comp, z0, f"{tag}_{i + 1}")
            draw(sk, shape)
            sk.done()
            ext = F.extrude(comp, sk.profiles(), z1 - z0, F.NEW, name=f"{tag}_{i + 1}")
            F.chamfer_top_outline(comp, ext, p.get("EdgeChamfer", 0.0), z1 - z0, f"Zkoseni_vanicky_{i + 1}", warn)
            tc = adsk.core.ObjectCollection.create()
            tc.add(ext.bodies.item(0))
            ci = comp.features.combineFeatures.createInput(body, tc)
            ci.operation = F.JOIN
            comp.features.combineFeatures.add(ci).name = f"{tag}_{i + 1}_k_desce"
    # battery tray: the bed of the remote as it is, the board thickness = top of the tray
    for q, h in zip(placed, hs):
        if "battery" in h:
            F.battery_beds(comp, body, mods, [q], dict(p, BoardThickness=h["battery"]), warn)
        if "switch" in h:          # switch tray: the switch bed of the remote (cavity from pozice.json)
            _, slot = F.load_modules()
            F.switch_beds(comp, body, mods, slot, [q], dict(p, BoardThickness=h["switch"]), warn)
    for i, ((z0, z1), shapes) in enumerate(grouped([c for h in hs for c in h["cut"]])):
        sk = F.Sk(comp, z0, f"Kapsy_{i + 1}")
        for s in shapes:
            draw(sk, s)
        sk.done()
        F.extrude(comp, sk.profiles(), z1 - z0, F.CUT, body, f"Kapsy_{i + 1}")
    holes = {}
    for h in hs:
        for x, y, z, d in h["holes"]:
            holes.setdefault((round(z, 4), d), []).append((x, y))
    for i, ((z, d), pts) in enumerate(sorted(holes.items())):
        sk = F.Sk(comp, z, f"Diry_{i + 1}")
        for x, y in pts:
            sk.circle(x, y, d / 2)
        sk.done()
        F.extrude(comp, sk.profiles(), -min(p["ScrewHoleDepth"], z - 0.6), F.CUT, body, f"Diry_{i + 1}")
    tw = [L.motor_tower(q, mods, p) for q in placed if q["code"] == "MOT"]
    if tw and tw[0]["short"] > 0.01:
        warn.append(f"Motor tower: {tw[0]['short']:.1f} mm missing below the can for the end bell and connector "
                    "(increase MotorBlockHeight)")


def build_board(comp, mods, placed, poly, p, warn, name="Deska", rim=True):
    """Base plate (with the rim on top for the main board) and the holders."""
    H = p["BoardThickness"]
    rh = p["RimHeight"] if rim else 0.0
    body = F.board_body(comp, poly, dict(p, BoardThickness=H + rh), warn, name)
    if rh > 0:
        sk = F.Sk(comp, H + rh, "Okraj")
        sk.polygon(L.rim_inner(poly, p))
        sk.done()
        F.extrude(comp, sk.profiles(), -rh, F.CUT, body, "Okraj")
    holder_features(comp, body, mods, placed, p, warn)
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


PREVIEW_CODES = ("RX", "SND", "SW", "BAT", "AAA", "SRV", "LED")    # mesh in the board frame


def add_preview(design, root, mods, placed, p, warn):
    """Sample fitting: the meshes of the parts on their holders, the motor standing in its tower,
    the speaker box standing in its ring with the cap screwed on."""
    holder = F.preview_holder(design, root, warn)
    cache = {}
    missing = [c for c in ("SND",) if any(q["code"] == c for q in placed)
               and not os.path.exists(os.path.join(F.MOD_DIR, mods[c]["preview"]))]
    if missing:
        warn.append("Sample fitting of the sound module: resources/sound/shield.stl missing (run scripts/import_sound.py)")
    for q in placed:
        code = q["code"]
        if code in missing:
            continue
        if code == "LH":                                   # turned by 90 degrees across the row
            try:
                F.place_module(design, holder, mods, code, cache, q["x"], q["y"], L.holders(q, mods, p)["seat"],
                               angle=-math.pi / 2 if q.get("turn") else None)
            except Exception:
                warn.append("Preview LH could not be inserted: " + traceback.format_exc().splitlines()[-1])
            continue
        if code.startswith("BOX"):
            # the box stands on the plate in its ring, the cable hole towards the sound module (-x);
            # the cap turned over (180 degrees about X) onto the thread
            m = mods[code]
            if not os.path.exists(os.path.join(F.MOD_DIR, m["preview"])):
                warn.append("Sample fitting of the speaker box: resources/sound/speaker_box_*.stl missing (run scripts/import_sound.py)")
                continue
            H = p["BoardThickness"]
            try:
                F.place_module(design, holder, mods, code, cache, q["x"], q["y"], H, turn=True)
                ms = dict(mods, BOXCAP=dict(m, label="Speaker box cap", preview=m["cap_preview"]))
                F.place_module(design, holder, ms, "BOXCAP", cache, q["x"], q["y"], H + m["cap_top_z"],
                               rot=[(1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, -1.0)])
            except Exception:
                warn.append("Preview of the speaker box could not be inserted: " + traceback.format_exc().splitlines()[-1])
            continue
        if code == "MOT":
            # the mesh lies (shaft +x, can centred on x = 0, axis at z = flats / 2, flats down and up);
            # standing: shaft up, flats towards +-y as the pocket, the rear face of the can on the ledge
            # the mesh without the free wires (MOT_stoji.stl, scripts/prepare_modules.py), else the whole one
            m = mods["MOT"]
            ms = dict(mods)
            st = m.get("preview_standing")
            if st and os.path.exists(os.path.join(F.MOD_DIR, st)):
                ms["MOT"] = dict(m, preview=st)
            try:
                F.place_module(design, holder, ms, code, cache, q["x"], q["y"] + m["can"]["flats"] / 2,
                               L.motor_tower(q, mods, p)["ledge"] + m["w"] / 2,
                               rot=[(0.0, -1.0, 0.0), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)])
            except Exception:
                warn.append("Preview MOT could not be inserted: " + traceback.format_exc().splitlines()[-1])
            continue
        if code in PREVIEW_CODES:
            F.place_part(design, holder, mods, code, cache, q["x"], q["y"], L.holders(q, mods, p)["seat"],
                         bool(q.get("flip")), False, [], warn)
        horn = mods["SRV"].get("horns", {}).get(str(int(round(p.get("ServoHorn", 0)))))
        if code == "SRV" and horn:
            # the servo horn on the shaft (mesh in the frame of the servo, scripts/prepare_modules.py)
            if os.path.exists(os.path.join(F.MOD_DIR, horn)):
                ms = dict(mods, SRVH=dict(mods["SRV"], label="Servo horn", preview=horn))
                try:
                    F.place_module(design, holder, ms, "SRVH", cache, q["x"], q["y"], L.holders(q, mods, p)["seat"])
                except Exception:
                    warn.append("Preview of the servo horn could not be inserted: " + traceback.format_exc().splitlines()[-1])
            elif "SRVH" not in cache:
                cache["SRVH"] = None
                warn.append(f"Sample fitting of the servo horn: {horn} missing (run scripts/prepare_previews.ps1)")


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
        F.start_command(CMD_ID, EVENT_ID, "CyberBrick receiver board", "Settings of the board and the test pieces",
                        L, VERSION, generate)
    except Exception:
        ui.messageBox("Error:\n{}".format(traceback.format_exc()))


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

        # discs (one for each motor) and test pieces in a column to the right of the board,
        # bottoms aligned to its bottom edge
        test_info = ""
        x_left = max(x for x, _ in poly) + 20.0
        y_next = min(y for _, y in poly)
        n_mot = sum(1 for q in placed if q["code"] == "MOT")
        if n_mot:
            R = vals["DiscDiameter"] / 2
            docc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            docc.component.name = "Kotouce_motoru"
            for i in range(n_mot):
                build_disc(docc.component, x_left + R + i * (2 * R + 6.0), y_next + R, vals["DiscHole"],
                           [], vals, f"Kotouc_{i + 1}")
            y_next += 2 * R + 10.0
            test_info += f"Kotouce_motoru (motor discs): {n_mot} x {2 * R:g} mm, hole {vals['DiscHole']:g} mm.\n"
        if int(round(vals.get("DiscHoleTest", 0))) == 1:
            # test discs for the tolerance of the shaft hole: the press fit depends on the printer
            R = vals["DiscDiameter"] / 2
            tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            tocc.component.name = "Zkusebni_kotouce"
            holes = L.disc_hole_steps(vals)
            for i, h in enumerate(holes):
                build_disc(tocc.component, x_left + R + i * (2 * R + 6.0), y_next + R, h,
                           L.disc_marks(i + 1, vals), vals, f"Zkusebni_kotouc_{i + 1}_dira_{h:g}")
            y_next += 2 * R + 10.0
            test_info += ("Zkusebni_kotouce (test discs): hole "
                          + ", ".join(f"{h:g} mm ({i + 1} {'bump' if i == 0 else 'bumps'})"
                                      for i, h in enumerate(holes)) + ".\n")
        for code in L.test_pieces(mods, vals):
            name = "Zkusebni_dil_" + L.TEST_NAMES[code]
            tocc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            tocc.component.name = name
            tp, tpoly = L.layout(mods, vals, code)
            dx = x_left - min(x for x, _ in tpoly)
            dy = y_next - min(y for _, y in tpoly)
            tp = [dict(q, x=q["x"] + dx, y=q["y"] + dy) for q in tp]
            tpoly = [(x + dx, y + dy) for x, y in tpoly]
            y_next = max(y for _, y in tpoly) + 10.0
            build_board(tocc.component, mods, tp, tpoly, vals, warn, name, rim=False)
            txs = [x for x, _ in tpoly]
            tys = [y for _, y in tpoly]
            test_info += f"{name}: {max(txs) - min(txs):.1f} x {max(tys) - min(tys):.1f} mm.\n"

        app.activeViewport.fit()
        xs = [x for x, _ in poly]
        ys = [y for _, y in poly]
        n_rx = sum(1 for q in placed if q["code"] in L.PCB_CODES)
        counts = {}
        for q in placed:
            counts[q["code"]] = counts.get(q["code"], 0) + 1
        msg = (f"Script version: {VERSION}\n"
               f"Receiver board: {max(xs) - min(xs):.1f} x {max(ys) - min(ys):.1f} mm, plate "
               f"{vals['BoardThickness']:g} mm with a {vals['RimHeight']:g} mm rim; the holders stand on the plate, "
               "the cables run on the plate.\n"
               f"PCB slots (receivers and sound modules) {n_rx} (PCB {L.receiver_seat(mods, vals) - vals['BoardThickness']:.1f} mm "
               f"above the plate), servos {counts.get('SRV', 0)}, motors {counts.get('MOT', 0)}"
               + f", LED hubs {counts.get('LH', 0)}, LEDs {counts.get('LED', 0)}.\n{test_info}\n"
               "To change: run the script again, the window offers the values of the active design.\n"
               "To print: right click the body Deska, Kotouc_... or Zkusebni_dil_... > Save As Mesh (Ukazka_osazeni is only a preview). "
               "Print the discs flat, hub up.")
        if warn:
            msg += "\n\nWARNING:\n" + "\n".join(warn)
        ui.messageBox(msg)
    except Exception:
        if ui:
            ui.messageBox("Error:\n{}".format(traceback.format_exc()))
