"""
CyberBrick Prototyping Remote Control - Fusion script.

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
The layout is in layout.py, module dimensions in moduly/moduly.json and the slot in
moduly/pozice.json (made by scripts/prepare_modules.py and scripts/prepare_slot.py from the
official CyberBrick CAD files).

Frame: X = right, Y = away from the user, Z = up, bottom of the board at Z = 0.
"""
import adsk.core
import adsk.fusion
import importlib
import json
import math
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import layout as L          # noqa: E402

MOD_DIR = os.path.join(HERE, "moduly")
VERSION = "2026-11-30 z4 (zaobleny konec kanalu az nahoru k bloku, tvar S souvisle)"
K = 0.1                     # mm -> cm (Fusion internal units)
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
app = None
ui = None


def read_params():
    vals = L.defaults()
    try:
        d = adsk.fusion.Design.cast(app.activeProduct)
        if d:
            for k, (_, unit_, _) in L.PARAMS.items():
                p = d.userParameters.itemByName(k)
                if p:
                    vals[k] = p.value * 10.0 if unit_ == "mm" else p.value
            up = d.userParameters
            old = {k: int(round(up.itemByName(k).value)) for k in ("BatteryCount", "BatteryType", "BatteryType2")
                   if up.itemByName(k)}
            if not up.itemByName("BatteryLeft") and "BatteryType" in old:
                # older designs: BatteryType (left) and BatteryType2 (right, 0 = none or, with
                # BatteryCount, 0 = same type)
                t1, t2 = old["BatteryType"], old.get("BatteryType2", 0)
                if "BatteryCount" in old:
                    n = old["BatteryCount"]
                    t1, t2 = (t1 if n >= 1 else 0), ((t2 or t1) if n >= 2 else 0)
                vals["BatteryLeft"], vals["BatteryRight"] = t1, t2
    except Exception:
        pass
    return vals


def write_params(design, vals):
    for k, (_, unit_, comment) in L.PARAMS.items():
        v = vals[k]
        expr = f"{v:g} {unit_}" if unit_ else f"{int(round(v))}"
        design.userParameters.add(k, adsk.core.ValueInput.createByString(expr), unit_, comment)


def plane_at(comp, z):
    if abs(z) < 1e-9:
        return comp.xYConstructionPlane
    inp = comp.constructionPlanes.createInput()
    inp.setByOffset(comp.xYConstructionPlane, adsk.core.ValueInput.createByReal(z * K))
    pl = comp.constructionPlanes.add(inp)
    pl.isLightBulbOn = False
    return pl


class Sk:
    """Sketch on a plane parallel to XY of a component, drawn in component mm."""

    def __init__(self, comp, z, name):
        self.z = z
        self.s = comp.sketches.add(plane_at(comp, z))
        self.s.name = name
        self.inv = self.s.transform.copy()          # sketch -> component space
        self.inv.invert()
        self.s.isComputeDeferred = True

    def pt(self, x, y):
        p = adsk.core.Point3D.create(x * K, y * K, self.z * K)
        p.transformBy(self.inv)
        return adsk.core.Point3D.create(p.x, p.y, 0.0)

    def rect(self, x0, y0, x1, y1):
        self.s.sketchCurves.sketchLines.addTwoPointRectangle(self.pt(x0, y0), self.pt(x1, y1))

    def circle(self, x, y, r):
        self.s.sketchCurves.sketchCircles.addByCenterRadius(self.pt(x, y), r * K)

    def polygon(self, pts):
        lines = self.s.sketchCurves.sketchLines
        sp = [self.pt(x, y) for x, y in pts]
        first = lines.addByTwoPoints(sp[0], sp[1])
        prev = first
        for q in sp[2:]:
            prev = lines.addByTwoPoints(prev.endSketchPoint, q)
        lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)

    def path(self, segs, dx=0.0, dy=0.0):
        """Closed path of ("line", a, b) and ("arc", a, mid, b) segments, shifted by (dx, dy)."""
        lines = self.s.sketchCurves.sketchLines
        arcs = self.s.sketchCurves.sketchArcs
        for kind, *q in segs:
            pts = [self.pt(x + dx, y + dy) for x, y in q]
            if kind == "line":
                lines.addByTwoPoints(pts[0], pts[1])
            else:
                arcs.addByThreePoints(pts[0], pts[1], pts[2])

    def done(self):
        self.s.isComputeDeferred = False
        return self

    def profiles(self):
        out = adsk.core.ObjectCollection.create()
        for pr in self.s.profiles:
            out.add(pr)
        return out


class SkYZ(Sk):
    """Sketch on a plane parallel to YZ at board x = x0, drawn in board (y, z) mm."""

    def __init__(self, comp, x0, name):
        if abs(x0) < 1e-9:
            plane = comp.yZConstructionPlane
        else:
            inp = comp.constructionPlanes.createInput()
            inp.setByOffset(comp.yZConstructionPlane, adsk.core.ValueInput.createByReal(x0 * K))
            plane = comp.constructionPlanes.add(inp)
            plane.isLightBulbOn = False
        self.x0 = x0
        self.s = comp.sketches.add(plane)
        self.s.name = name
        self.inv = self.s.transform.copy()
        self.inv.invert()
        self.s.isComputeDeferred = True

    def pt(self, y, z):
        p = adsk.core.Point3D.create(self.x0 * K, y * K, z * K)
        p.transformBy(self.inv)
        return adsk.core.Point3D.create(p.x, p.y, 0.0)

    def line(self, a, b):
        self.s.sketchCurves.sketchLines.addByTwoPoints(self.pt(*a), self.pt(*b))

    def arc(self, a, mid, b):
        self.s.sketchCurves.sketchArcs.addByThreePoints(self.pt(*a), self.pt(*mid), self.pt(*b))


def battery_cradle(comp, body, q, m, p):
    """Bed of a battery pack following its cross-section (rounded rectangle), like the
    MalcTheOracle board: flat bottom and arcs of the pack corner radius (+ clearance) on both
    long sides, straight ends. Sketched across the pack (YZ), extruded along its length (X)."""
    c = p["Clearance"]
    H, fl = p["BoardThickness"], L.battery_floor(p)
    pr = m["profile"]
    R = pr["r"] + c
    yc = pr["w"] / 2 - pr["r"]                    # centres of the corner arcs
    zc = fl + R                                   # the pack lies on the floor
    top = H + 1.0
    x0, y0, x1, y1 = L.bed_rect(q, {q["code"]: m}, p)
    cy = q["y"]
    k = 0.7071067811865476
    sk = SkYZ(comp, x0, "Luzko_baterie")
    wall_z = min(zc, top)
    sk.line((cy - yc - R, top), (cy - yc - R, wall_z))
    sk.arc((cy - yc - R, zc), (cy - yc - R * k, zc - R * k), (cy - yc, zc - R))
    sk.line((cy - yc, fl), (cy + yc, fl))
    sk.arc((cy + yc, zc - R), (cy + yc + R * k, zc - R * k), (cy + yc + R, zc))
    sk.line((cy + yc + R, wall_z), (cy + yc + R, top))
    sk.line((cy + yc + R, top), (cy - yc - R, top))
    sk.done()
    extrude(comp, sk.profiles(), x1 - x0, CUT, body, "Luzko_baterie")


def extrude(comp, profiles, depth, op, body=None, name=None):
    """Extrude from the sketch plane: depth > 0 up (+Z), depth < 0 down."""
    if profiles.count == 0 or abs(depth) < 1e-6:
        return None
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(profiles, op)
    dist = adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(abs(depth) * K))
    direction = (adsk.fusion.ExtentDirections.PositiveExtentDirection if depth > 0
                 else adsk.fusion.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(dist, direction)
    if body is not None:
        inp.participantBodies = [body]
    f = ext.add(inp)
    if name:
        f.name = name
    return f


def switch_beds(comp, body, mods, slot, items, p, warn):
    """Beds for the power switches: recess, one rounded cavity (slot["switch_cavity"], from
    scripts/prepare_slot.py; the material right of it carries the screw hole) and screw hole."""
    if not items:
        return
    H = p["BoardThickness"]
    rec = p["PcbRecess"]
    z = H - rec
    sk = Sk(comp, H, "Luzka_vypinacu")
    for q in items:
        sk.path(L.bed_path(L.bed_rect(q, mods, p), L.item_radii(q, slot, p), p))
    sk.done()
    extrude(comp, sk.profiles(), -rec, CUT, body, "Luzka_vypinacu")

    m = mods["SW"]
    depth, short = L.cavity_depth(m["below"], p)
    if short:
        warn.append(f"Vypinac: dutina potrebuje {m['below'] + p['CavityMargin']:.1f} mm, vejde se {depth:.1f} mm")
    sk = Sk(comp, z, "Dutiny_vypinacu")
    for q in items:
        sk.path(L.flip_path(slot["switch_cavity"], q.get("flip")), q["x"], q["y"])   # flip: turned 180
    sk.done()
    extrude(comp, sk.profiles(), -depth, CUT, body, "Dutiny_vypinacu")
    holes = [(q["x"] + (-hx if q.get("flip") else hx), q["y"] + hy) for q in items for hx, hy, _ in m["holes"]]
    screw_holes(comp, body, z, holes, p, "Diry_vypinacu")


def convex_vertical_edges(body, keep=None):
    """Convex vertical straight edges of a body between two planar faces at about 90 degrees;
    keep(mid, normal1, normal2) may reject an edge (positions in cm)."""
    out = []
    tol = 0.002
    for e in body.edges:
        if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if abs(a.x - b.x) > tol or abs(a.y - b.y) > tol or e.faces.count != 2:
            continue
        fs = [e.faces.item(0), e.faces.item(1)]
        if any(fc.geometry.surfaceType != adsk.core.SurfaceTypes.PlaneSurfaceType for fc in fs):
            continue
        mid = adsk.core.Point3D.create(a.x, a.y, (a.z + b.z) / 2)
        ns = [fc.evaluator.getNormalAtPoint(mid)[1] for fc in fs]
        if abs(ns[0].dotProduct(ns[1])) > 0.5:
            continue                            # not a corner of about 90 degrees
        d = ns[0].copy()
        d.add(ns[1])
        d.normalize()
        d.scaleBy(0.01)                         # 0.1 mm diagonally away from the edge
        probe = mid.copy()
        probe.translateBy(d)
        if body.pointContainment(probe) != adsk.fusion.PointContainment.PointOutsidePointContainment:
            continue                            # concave
        if keep is None or keep(mid, ns[0], ns[1]):
            out.append(e)
    return out


def raised_blocks(comp, body, slots, placed, mods, slot, z, ph, p, warn):
    """The blocks with the holes rise up to the module PCB, CableGap above the top surface: the
    slot pocket is filled up again except the cavity, which stays open along the slot, so a cable
    runs below the module through it. The blocks are rebuilt as separate bodies from the channel
    floor up and joined to the board: their convex vertical corners are rounded with one radius
    (BedRound) all the way down where the edge is free (a channel or the cavity on both sides),
    above the top surface everywhere."""
    H = p["BoardThickness"]
    depth, _ = L.cavity_depth(slot["below"], p)
    zf = z - depth                               # channel and cavity floor
    top = z + ph
    rects = [L.item_rect(q, mods, slot, p) for q in slots]
    # the old blocks below the recess go, the new ones replace them
    sk = Sk(comp, zf, "Bloky_pozic_puvodni")
    for r in rects:
        sk.rect(*r)
    sk.done()
    extrude(comp, sk.profiles(), z - zf, CUT, body, "Bloky_pozic_puvodni")
    tools = []
    for name, z0, z1 in (("Bloky_pozic_spodek", zf, H), ("Bloky_pozic_vrsek", H, top)):
        sk = Sk(comp, z0, name)
        for r in rects:
            sk.rect(*r)
        sk.done()
        f = extrude(comp, sk.profiles(), z1 - z0, NEW, None, name)
        tools.append([f.bodies.item(i) for i in range(f.bodies.count)])
    sk = Sk(comp, zf, "Dutiny_v_blocich")
    for q in slots:
        sk.path(L.cavity_path_sharp(slot, L.slot_cavity_key(q, placed, p), p), q["x"], q["y"])
    sk.done()
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(sk.profiles(), CUT)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal((top - zf) * K)),
                         adsk.fusion.ExtentDirections.PositiveExtentDirection)
    inp.participantBodies = tools[0] + tools[1]
    ext.add(inp).name = "Dutiny_v_blocich"
    lower = [b for b in comp.bRepBodies if b.name != body.name and b.boundingBox.maxPoint.z < (H + 0.01) * K]
    upper = [b for b in comp.bRepBodies if b.name != body.name and b.boundingBox.minPoint.z > (H - 0.01) * K]
    rr = p.get("BedRound", 0.0)
    if rr > 0:
        is_open = L.open_test(placed, mods, slot, p)

        def free(mid, n1, n2):                   # empty space on both sides of the edge
            return all(is_open((mid.x + n.x * 0.03) / K, (mid.y + n.y * 0.03) / K) for n in (n1, n2))
        edges = adsk.core.ObjectCollection.create()
        for b in lower:
            for e in convex_vertical_edges(b, free):
                edges.add(e)
        for b in upper:
            for e in convex_vertical_edges(b):
                edges.add(e)
        if edges.count:
            try:
                feats = comp.features.filletFeatures
                fi = feats.createInput()
                fi.addConstantRadiusEdgeSet(edges, adsk.core.ValueInput.createByReal(rr * K), False)
                feats.add(fi).name = "Zaobleni_bloku"
            except Exception as ex:
                warn.append(f"Zaobleni zvysenych bloku se nepodarilo ({ex}), rohy zustaly ostre")
    tc = adsk.core.ObjectCollection.create()
    for b in comp.bRepBodies:
        if b.name != body.name:
            tc.add(b)
    ci = comp.features.combineFeatures.createInput(body, tc)
    ci.operation = JOIN
    comp.features.combineFeatures.add(ci).name = "Bloky_k_desce"


def screw_holes(comp, body, z, holes, p, name):
    if not holes:
        return
    sk = Sk(comp, z, name)
    for x, y in holes:
        sk.circle(x, y, p["ScrewHoleDiameter"] / 2)
    sk.done()
    extrude(comp, sk.profiles(), -min(p["ScrewHoleDepth"], z - 0.6), CUT, body, name)


def chamfer_outline(comp, base, p, warn):
    """Equal distance chamfer of the outer top and bottom edges of the board (right after the base
    extrude, so the top face has only its outline)."""
    d = p.get("EdgeChamfer", 0.0)
    if d <= 0:
        return
    if 2 * d >= p["BoardThickness"]:
        warn.append(f"EdgeChamfer {d:g} mm je moc velke pro desku {p['BoardThickness']:g} mm, vynechano")
        return
    edges = adsk.core.ObjectCollection.create()
    for faces in (base.startFaces, base.endFaces):
        for face in faces:
            for loop in face.loops:
                if loop.isOuter:
                    for e in loop.edges:
                        edges.add(e)
    feats = comp.features.chamferFeatures
    dist = adsk.core.ValueInput.createByReal(d * K)
    try:
        inp = feats.createInput2()
        inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, dist, True)
    except AttributeError:                       # older API
        inp = feats.createInput(edges, True)
        inp.setToEqualDistance(dist)
    feats.add(inp).name = "Zkoseni_obvodu"


def strap_fillet(comp, body, bed, groove, p, warn):
    """Round the edges where the strap bends from the slot into the groove: the straight edges at
    the groove ceiling along the inner edges of the slots (bed[1] and bed[3])."""
    rr = p.get("StrapRound", 0.0)
    if rr <= 0 or p["StrapDepth"] <= 0:
        return
    zd = p["StrapDepth"] * K
    tol = 0.002
    edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        if e.geometry.curveType != adsk.core.Curve3DTypes.Line3DCurveType:
            continue
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if abs(a.z - zd) > tol or abs(b.z - zd) > tol or abs(a.y - b.y) > tol:
            continue
        if not any(abs(a.y - y * K) < tol for y in (bed[1], bed[3])):
            continue
        if min(a.x, b.x) < groove[0] * K - tol or max(a.x, b.x) > groove[2] * K + tol:
            continue
        edges.add(e)
    if edges.count == 0:
        warn.append("Zaobleni hrany pasku: hrany nenalezeny, vynechano")
        return
    try:
        feats = comp.features.filletFeatures
        inp = feats.createInput()
        inp.addConstantRadiusEdgeSet(edges, adsk.core.ValueInput.createByReal(rr * K), False)
        feats.add(inp).name = "Zaobleni_pasku"
    except Exception as ex:
        warn.append(f"Zaobleni hrany pasku se nepodarilo ({ex}), vynechano")


def battery_chamfer(comp, body, region, p, warn):
    """Chamfer of the top edge of a battery bed together with the strap slots next to it (they
    touch the bed, so on the top face they form one opening). region = (x0, y0, x1, y1) mm that
    holds the whole opening."""
    d = p.get("BatteryChamfer", 0.0)
    if d <= 0:
        return
    zt = p["BoardThickness"] * K
    tol = 0.002
    x0, y0, x1, y1 = (v * K for v in region)
    edges = adsk.core.ObjectCollection.create()
    for face in body.faces:
        if face.geometry.surfaceType != adsk.core.SurfaceTypes.PlaneSurfaceType:
            continue
        if abs(face.pointOnFace.z - zt) > tol or face.geometry.normal.z < 0.99:
            continue
        for loop in face.loops:
            if loop.isOuter:
                continue
            pts = [v.geometry for e in loop.edges for v in (e.startVertex, e.endVertex)]
            if all(x0 - tol <= q.x <= x1 + tol and y0 - tol <= q.y <= y1 + tol for q in pts):
                for e in loop.edges:
                    edges.add(e)
    if edges.count == 0:
        warn.append("Zkoseni luzka baterie: hrany nenalezeny, vynechano")
        return
    feats = comp.features.chamferFeatures
    dist = adsk.core.ValueInput.createByReal(d * K)
    try:
        try:
            inp = feats.createInput2()
            inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, dist, True)
        except AttributeError:
            inp = feats.createInput(edges, True)
            inp.setToEqualDistance(dist)
        feats.add(inp).name = "Zkoseni_luzka_baterie"
    except Exception as ex:
        warn.append(f"Zkoseni luzka baterie se nepodarilo ({ex}), vynechano")


def build_board(comp, mods, slot, placed, poly, p, warn, name="Deska"):
    H = p["BoardThickness"]
    rec = p["PcbRecess"]
    sk = Sk(comp, 0.0, "Obrys_desky")
    sk.polygon(poly)
    sk.done()
    base = extrude(comp, sk.profiles(), H, NEW, name=name)
    body = base.bodies.item(0)
    body.name = name
    chamfer_outline(comp, base, p, warn)

    slots = [q for q in placed if q["code"] == "SLOT"]
    if slots:
        sk = Sk(comp, H, "Pozice")
        for q in slots:
            sk.path(L.bed_path(L.item_rect(q, mods, slot, p), L.pocket_radii(q, placed, mods, slot, p), p))
        sk.done()
        extrude(comp, sk.profiles(), -rec, CUT, body, "Pozice")

        z = H - rec
        depth, short = L.cavity_depth(slot["below"], p)
        if short:
            warn.append(f"Pozice: dutiny potrebuji {slot['below'] + p['CavityMargin']:.1f} mm, "
                        f"vejde se {depth:.1f} mm (zvys BoardThickness)")
        # one continuous cavity per slot (lines and arcs from scripts/prepare_slot.py); the material
        # left around it is the ledge and the blocks with the screw holes
        sk = Sk(comp, z, "Dutiny_pozic")
        for q in slots:
            sk.path(slot["cavity_paths"][L.slot_cavity_key(q, placed, p)], q["x"], q["y"])
        sk.done()
        extrude(comp, sk.profiles(), -depth, CUT, body, "Dutiny_pozic")
        ph = L.post_height(p)
        if ph > 0:
            raised_blocks(comp, body, slots, placed, mods, slot, z, ph, p, warn)
        screw_holes(comp, body, z + ph, [(q["x"] + x, q["y"] + y) for q in slots for x, y in slot["holes"]],
                    p, "Diry_pozic")

    switch_beds(comp, body, mods, slot, [q for q in placed if q["code"] == "SW"], p, warn)

    bats = [q for q in placed if q["code"] in ("BAT", "AAA")]
    for q in bats:
        m = mods[q["code"]]
        if m.get("profile"):
            battery_cradle(comp, body, q, m, p)
        else:                                      # 3x AAA box: plain rectangular bed
            sk = Sk(comp, H, "Luzko_baterie")
            sk.rect(*L.bed_rect(q, mods, p))
            sk.done()
            extrude(comp, sk.profiles(), -L.battery_depth(p), CUT, body, "Luzko_baterie")
        slots_, groove = L.strap_rects(q, mods, p)
        if groove:
            sk = Sk(comp, H, "Otvory_pasku")
            for path in L.strap_slot_paths(slots_, p):
                sk.path(path)
            sk.done()
            extrude(comp, sk.profiles(), -H, CUT, body, "Otvory_pasku")
            sk = Sk(comp, 0.0, "Drazka_pasku")
            sk.path(L.strap_groove_path(groove, p))
            sk.done()
            extrude(comp, sk.profiles(), p["StrapDepth"], CUT, body, "Drazka_pasku")
            strap_fillet(comp, body, (0, slots_[1][3], 0, slots_[0][1]), groove, p, warn)
        br = L.bed_rect(q, mods, p)
        if groove:
            br = (min(br[0], groove[0]), min(br[1], groove[1]), max(br[2], groove[2]), max(br[3], groove[3]))
        battery_chamfer(comp, body, (br[0] - 0.1, br[1] - 0.1, br[2] + 0.1, br[3] + 0.1), p, warn)

    pas = L.passages(placed, mods, slot, p)
    if pas:
        # crossing channels drawn in one sketch would enclose whole slots as extra profiles (and
        # cut them away), so each sketch gets only rectangles that do not touch each other
        depth, _ = L.cavity_depth(slot["below"], p)
        for i, group in enumerate(L.disjoint_groups(pas)):
            sk = Sk(comp, H, f"Kanaly_kabelu_{i + 1}")
            for r in group:
                sk.path(L.cut_path(r, placed, mods, slot, p))     # channel ends rounded
            sk.done()
            extrude(comp, sk.profiles(), -(rec + depth), CUT, body, f"Kanaly_kabelu_{i + 1}")
        # channel corners rounded only below the bed pockets: square again at the top
        squares = L.bed_edge_squares(placed, mods, slot, p)
        if squares:
            sk = Sk(comp, H, "Rohy_kanalu_u_luzek")
            for r in squares:
                sk.rect(*r)
            sk.done()
            extrude(comp, sk.profiles(), -rec, CUT, body, "Rohy_kanalu_u_luzek")
        # outer corners of the walls between the channels, rounded like the bed corners inside
        corners = L.channel_corners(placed, mods, slot, p)
        if corners:
            sk = Sk(comp, H, "Zaobleni_kanalu")
            for c in corners:
                sk.path(c)
            sk.done()
            extrude(comp, sk.profiles(), -(rec + depth), CUT, body, "Zaobleni_kanalu")
        fills = L.channel_end_fills(placed, mods, slot, p)
        if fills:
            # the rounded channel ends at the raised blocks go up to the block top as well
            sk = Sk(comp, H, "Konce_kanalu_k_blokum")
            for c in fills:
                sk.path(c)
            sk.done()
            extrude(comp, sk.profiles(), L.pcb_seat(p) - H, JOIN, body, "Konce_kanalu_k_blokum")
    return body


def place_module(design, parent, mods, code, cache, x, y, z, turn=False):
    """Occurrence of the preview mesh of module `code` at (x, y, z), turned by 180 degrees about Z
    when `turn`; the component is made once."""
    mat = adsk.core.Matrix3D.create()
    if turn:
        mat.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    mat.translation = adsk.core.Vector3D.create(x * K, y * K, z * K)
    if code in cache:
        return parent.occurrences.addExistingComponent(cache[code], mat)
    m = mods[code]
    occ = parent.occurrences.addNewComponent(mat)
    c = occ.component
    c.name = f"{code}_{m['label']}"
    path = os.path.join(MOD_DIR, m["preview"])
    if design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
        bf = c.features.baseFeatures.add()
        bf.startEdit()
        c.meshBodies.add(path, adsk.fusion.MeshUnits.MillimeterMeshUnit, bf)
        bf.finishEdit()
        bf.name = code
    else:
        c.meshBodies.add(path, adsk.fusion.MeshUnits.MillimeterMeshUnit)
    cache[code] = c
    adsk.doEvents()
    return occ


PROJECT_DIR = os.path.normpath(os.path.join(HERE, "..", ".."))


def place_step(design, parent, mods, code, cache, x, y, z, turn=False):
    """Occurrence of the module `code` imported from its STEP file at (x, y, z), turned by 180
    degrees about Z when `turn`. The STEP is imported once into an inner component placed by
    step_to_board (from scripts/align_step.py), so it lies like the preview mesh."""
    mat = adsk.core.Matrix3D.create()
    if turn:
        mat.setToRotation(math.pi, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    mat.translation = adsk.core.Vector3D.create(x * K, y * K, z * K)
    key = code + "_STEP"
    if key in cache:
        return parent.occurrences.addExistingComponent(cache[key], mat)
    m = mods[code]
    occ = parent.occurrences.addNewComponent(mat)
    c = occ.component
    c.name = f"{code}_{m['label']}_STEP"
    B = m["step_to_board"]
    frame = adsk.core.Matrix3D.create()
    frame.setWithArray([B[i][j] * (K if j == 3 and i < 3 else 1.0) for i in range(4) for j in range(4)])
    inner = c.occurrences.addNewComponent(frame)
    inner.component.name = f"{code}_STEP_data"
    im = app.importManager
    im.importToTarget(im.createSTEPImportOptions(os.path.join(PROJECT_DIR, m["step"])), inner.component)
    cache[key] = c
    adsk.doEvents()
    return occ


PREVIEW_COLOR = (235, 120, 20)    # orange, stands out against the grey board


def preview_appearance(design, warn):
    """Own appearance for the sample fitting: a copy of a library plastic / paint with its colour
    set to PREVIEW_COLOR (made once per design)."""
    name = "Ukazka_osazeni_barva"
    a = design.appearances.itemByName(name)
    if a:
        return a
    base = None
    wanted = ("Plastic - Glossy (Blue)", "Paint - Enamel Glossy (Blue)", "Plastic - Matte (Blue)")
    for lib in app.materialLibraries:
        try:
            for w in wanted:
                base = lib.appearances.itemByName(w)
                if base:
                    break
            if not base:
                for i in range(lib.appearances.count):
                    if lib.appearances.item(i).name.startswith("Plastic"):
                        base = lib.appearances.item(i)
                        break
        except Exception:
            base = None
        if base:
            break
    if not base:
        warn.append("Barva ukazky osazeni: v knihovne vzhledu neni plast, vynechano")
        return None
    a = design.appearances.addByCopy(base, name)
    colors = [c for c in (adsk.core.ColorProperty.cast(q) for q in a.appearanceProperties) if c]
    main = [c for c in colors if c.id in ("opaque_albedo", "generic_diffuse", "surface_albedo")]
    done = False
    for cp in main or colors[:1]:            # the base colour, else the first colour property
        try:
            cp.value = adsk.core.Color.create(*PREVIEW_COLOR, 255)
            done = True
        except Exception:
            pass
    if not done:
        warn.append("Barva ukazky osazeni: barvu se nepodarilo nastavit")
    return a


def add_preview(design, root, mods, slot, placed, p, warn):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    holder = occ.component
    holder.name = "Ukazka_osazeni"
    step_mode = int(round(p.get("ShowModules", 1))) == 2     # bodies from the STEP files
    no_step = []
    try:                                     # contrasting colour over the whole sample fitting
        look = preview_appearance(design, warn)
        if look:
            occ.appearance = look
    except Exception:
        warn.append("Barva ukazky osazeni: " + traceback.format_exc().splitlines()[-1])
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
            z = H - L.battery_depth(p)
        elif code == "SW":
            z = H - p["PcbRecess"]
        else:
            z = L.pcb_seat(p)                # slot modules lie on the posts
        try:
            if step_mode and mods[code].get("step_to_board") and os.path.exists(os.path.join(PROJECT_DIR, mods[code]["step"])):
                place_step(design, holder, mods, code, cache, x, y, z, bool(q.get("flip")))
            else:
                if step_mode and code not in no_step:
                    no_step.append(code)
                place_module(design, holder, mods, code, cache, x, y, z, bool(q.get("flip")))
        except Exception:
            warn.append(f"Nahled {code} se nepodarilo vlozit: " + traceback.format_exc().splitlines()[-1])
    if no_step:
        warn.append("Ukazka ze STEP: pro " + ", ".join(no_step) + " chybi prevod nebo soubor STEP, pouzit mesh "
                    "(spustit CyberBrick_StepExport a scripts/align_step.py)")


CMD_ID = "CyberBrickRemoteSetup"
EVENT_ID = "CyberBrickRemoteGenerate"
_handlers = []              # Fusion keeps only weak references to event handlers
_chosen = {}


def add_dialog_inputs(inputs, vals):
    """Settings window: one input per parameter, filled with vals (layout.DIALOG_*)."""
    inputs.addTextBoxCommandInput("verze", "Verze", VERSION, 1, True)
    for gi, (title, expanded, keys) in enumerate(L.dialog_groups()):
        grp = inputs.addGroupCommandInput(f"skupina{gi}", title)
        grp.isExpanded = expanded
        ch = grp.children
        for k in keys:
            label = L.DIALOG_LABELS.get(k, k)
            unit_, comment = L.PARAMS[k][1], L.PARAMS[k][2]
            v = vals[k]
            if k in L.DIALOG_CHOICES:
                inp = ch.addDropDownCommandInput(k, label, adsk.core.DropDownStyles.TextListDropDownStyle)
                for i, text in enumerate(L.DIALOG_CHOICES[k]):
                    inp.listItems.add(text, i == int(round(v)), "")
            elif k in L.DIALOG_CHECKS:
                inp = ch.addBoolValueInput(k, label, True, "", bool(int(round(v))))
            elif unit_ == "mm":
                inp = ch.addValueInput(k, label, "mm", adsk.core.ValueInput.createByReal(v * K))
            else:
                lo, hi = L.DIALOG_LIMITS.get(k, (0, 20))
                inp = ch.addIntegerSpinnerCommandInput(k, label, lo, hi, 1, int(round(v)))
            inp.tooltip = comment


def dialog_values(inputs):
    vals = {}
    for k, (_, unit_, _) in L.PARAMS.items():
        inp = inputs.itemById(k)
        if k in L.DIALOG_CHOICES:
            vals[k] = adsk.core.DropDownCommandInput.cast(inp).selectedItem.index
        elif k in L.DIALOG_CHECKS:
            vals[k] = 1 if adsk.core.BoolValueCommandInput.cast(inp).value else 0
        elif unit_ == "mm":
            vals[k] = adsk.core.ValueCommandInput.cast(inp).value * 10.0
        else:
            vals[k] = adsk.core.IntegerSpinnerCommandInput.cast(inp).value
    return vals


class _Created(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            cmd = args.command
            cmd.okButtonText = "Vygenerovat"
            cmd.setDialogInitialSize(420, 560)
            for h, ev in ((_Execute(), cmd.execute), (_Destroy(), cmd.destroy)):
                ev.add(h)
                _handlers.append(h)
            add_dialog_inputs(cmd.commandInputs, read_params())
        except Exception:
            ui.messageBox("Chyba okna:\n{}".format(traceback.format_exc()))


class _Execute(adsk.core.CommandEventHandler):
    def notify(self, args):
        try:
            _chosen["vals"] = dialog_values(args.command.commandInputs)
        except Exception:
            ui.messageBox("Chyba okna:\n{}".format(traceback.format_exc()))


class _Destroy(adsk.core.CommandEventHandler):
    def notify(self, args):
        # generate only after the command has ended (it makes a new document)
        if "vals" in _chosen:
            app.fireCustomEvent(EVENT_ID, "")
        else:
            finish()


class _Generate(adsk.core.CustomEventHandler):
    def notify(self, args):
        try:
            generate(_chosen.pop("vals"))
        finally:
            finish()


def finish():
    try:
        app.unregisterCustomEvent(EVENT_ID)
    except Exception:
        pass
    d = ui.commandDefinitions.itemById(CMD_ID)
    if d:
        d.deleteMe()
    adsk.terminate()


def run(context):
    """Opens the settings window (filled from the active design's parameters, else layout.py);
    Vygenerovat builds a new design with those values."""
    global app, ui
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        importlib.reload(L)
        _chosen.clear()
        old = ui.commandDefinitions.itemById(CMD_ID)
        if old:
            old.deleteMe()
        try:
            app.unregisterCustomEvent(EVENT_ID)
        except Exception:
            pass
        gen = _Generate()
        app.registerCustomEvent(EVENT_ID).add(gen)
        _handlers.append(gen)
        cdef = ui.commandDefinitions.addButtonDefinition(CMD_ID, "Deska ovladače CyberBrick",
                                                         "Nastavení desky a zkušebních dílů")
        created = _Created()
        cdef.commandCreated.add(created)
        _handlers.append(created)
        cdef.execute()
        adsk.autoTerminate(False)
    except Exception:
        ui.messageBox("Chyba:\n{}".format(traceback.format_exc()))


def generate(vals):
    try:
        with open(os.path.join(MOD_DIR, "moduly.json"), encoding="utf-8") as fh:
            mods = json.load(fh)
        with open(os.path.join(MOD_DIR, "pozice.json"), encoding="utf-8") as fh:
            slot = json.load(fh)
        placed, poly = L.layout(mods, slot, vals)
        warn = []

        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        write_params(design, vals)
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
        offs = "\n".join(f"  {mods[c]['label']}: posun stredu {slot['place'][c][0]:+g} / {slot['place'][c][1]:+g} mm, "
                         f"diry {', '.join(f'({x:g}; {y:g})' for x, y in slot['uses'][c])}"
                         for c in L.SLOT_MODULES)
        msg = (f"Verze skriptu: {VERSION}\n"
               f"Deska ovladace: {max(xs) - min(xs):.1f} x {max(ys) - min(ys):.1f} x {vals['BoardThickness']:g} mm"
               + (f" (se zvysenymi bloky {L.pcb_seat(vals):g} mm)" if L.post_height(vals) > 0 else "") + ", "
               f"pozic {n_slots}.\n{test_info}\nKazda pozice bere joystick, tlacitko, kolebku i vysilac:\n{offs}\n\n"
               "Zmena: skript spustit znovu, okno nabidne hodnoty aktivniho designu.\n"
               "Tisk: pravy klik na teleso Deska nebo Zkusebni_dil_... > Save As Mesh (Ukazka_osazeni je jen nahled).")
        if warn:
            msg += "\n\nPOZOR:\n" + "\n".join(warn)
        ui.messageBox(msg)
    except Exception:
        if ui:
            ui.messageBox("Chyba:\n{}".format(traceback.format_exc()))
