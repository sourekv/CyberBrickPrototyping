"""Prepares the data of the CyberBrick modules for the product Fusion scripts (shared data in
fusion/common/modules).

For each part from resources/cad it:
  - transforms the STL into the "board frame": X/Y = plane of the PCB, PCB centre at the origin,
    Z up, bottom face of the PCB at Z = 0 (for the batteries the bottom of the body at Z = 0),
  - measures the PCB outline (rectangle), the mounting holes (d 2.4-3.0 mm), and how far the
    components reach below and above the PCB,
  - saves a simplified preview (vertex clustering) to fusion/common/modules/<code>.stl,
  - records the path of the STEP file (step) and the transform from the original STL into the board
    frame (stl_to_board, 4x4 matrix in mm); the STEP -> board transform is added by scripts/align_step.py,
  - writes everything to fusion/common/modules/modules.json.
"""
import json
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / "resources" / "cad"
OUT = ROOT / "fusion" / "common" / "modules"

# code: (STL name pattern, axis normal to the PCB, "up" direction +1/-1, board X axis, label)
PCB_MODULES = {
    "TX": ("Remote Control Transmitter-XA003-XA005", 1, +1, 0, "Transmitter XA003 + XA005"),
    "J2": ("Dual-Axis Channel Joystick", 1, +1, 0, "Dual-axis joystick XA011"),
    "J1": ("Single-Axis Channel Joystick", 1, +1, 0, "Single-axis joystick XA009"),
    "BTN": ("Button Board with 2Pin", 1, +1, 0, "Button XA008"),
    "RCK": ("Rocker Switch Board", 1, +1, 0, "Three-position rocker XA010"),
    "SW": ("Power Switch Board", 1, +1, 0, "Switch XA007"),
    # receiver: pin headers S1..S4, M1, M2 and power facing up, the XA003 core hangs below the XA004 PCB
    "RX": ("Remote Control Receiver-XA003-XA004", 1, +1, 0, "Receiver XA003 + XA004"),
    # LED hub: narrow strip 6 x 28 mm, standing upright in the CAD (length = CAD Z), components on +Y
    "LH": ("Connector-XA006", 1, +1, 2, "LED hub WS2812 XA006"),
    # RGBW LED: 6 x 6 mm board 1 mm thick, LED and IDC connector on +Y
    "LED": ("IDC-KB003", 1, +1, 2, "RGBW LED WS2812 KB003", 1.0),
}
PCB_T = 1.6
GRID = 0.25           # vertex clustering grid for the preview meshes (mm)


def frame(up_axis, up_sign, x_axis):
    ex = np.eye(3)[x_axis]
    ez = np.eye(3)[up_axis] * up_sign
    ey = np.cross(ez, ex)
    return np.vstack([ex, ey, ez])           # rows = board X, Y, Z in CAD coordinates


def to_board(R, origin):
    """4x4 matrix (mm) of the map p -> R (p - origin) from the CAD STL frame to the board frame."""
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = -R @ np.asarray(origin, float)
    return [[round(float(v), 6) for v in row] for row in M]


def find_step(stl):
    """STEP file in the same CAD folder as the STL (path relative to the project root). With more
    STEP files in the folder (servo arms, motor with gearbox) the one with the same name wins."""
    top = CAD / stl.relative_to(CAD).parts[0]
    hits = [p for p in top.rglob("*") if p.suffix.lower() in (".stp", ".step")]
    if len(hits) > 1:
        hits = [p for p in hits if p.stem.strip() == stl.stem.strip()]
    return hits[0].relative_to(ROOT).as_posix() if len(hits) == 1 else None


def decimate(m, grid=GRID):
    v = np.round(m.vertices / grid).astype(np.int64)
    uniq, inv = np.unique(v, axis=0, return_inverse=True)
    f = inv.reshape(-1)[m.faces]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f = f[ok]
    keep = np.unique(np.sort(f, axis=1), axis=0, return_index=True)[1]
    f = f[np.sort(keep)]
    return trimesh.Trimesh(uniq * grid, f, process=False)


def find_stl(pattern):
    hits = [p for p in CAD.rglob("*.stl") if pattern in p.name]
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


def pcb_module(code, pattern, up_axis, up_sign, x_axis, label, pcb_t=PCB_T):
    stl = find_stl(pattern)
    m = trimesh.load_mesh(stl)
    n = m.face_normals[:, up_axis]
    # PCB faces = the two largest flat levels facing +-up, 1.6 mm apart
    sel = np.abs(n) > 0.99
    lv = np.round(m.triangles_center[sel, up_axis] / 0.05) * 0.05
    acc = {}
    for level, a in zip(lv, m.area_faces[sel]):
        acc[round(float(level), 2)] = acc.get(round(float(level), 2), 0.0) + a
    top_level = max(acc, key=acc.get)
    pair = [l for l in acc if abs(abs(l - top_level) - pcb_t) < 0.06]
    other = max(pair, key=acc.get)
    lo_face = min(top_level, other) if up_sign > 0 else max(top_level, other)
    mid = (top_level + other) / 2
    normal = np.eye(3)[up_axis]
    sec = m.section(plane_origin=normal * mid, plane_normal=normal)
    R = frame(up_axis, up_sign, x_axis)
    # outline = biggest loop, in board X/Y
    loops = [np.asarray(d) for d in sec.discrete]
    loops_xy = [(l @ R.T)[:, :2] for l in loops]
    big = max(range(len(loops)), key=lambda i: np.ptp(loops_xy[i], axis=0).prod())
    lo, hi = loops_xy[big].min(0), loops_xy[big].max(0)
    c_xy = (lo + hi) / 2
    origin = R.T @ np.array([c_xy[0], c_xy[1], 0.0])
    origin[up_axis] = lo_face
    holes = []
    for i, l in enumerate(loops_xy):
        if i == big:
            continue
        c = l[:-1].mean(0)
        r = np.linalg.norm(l[:-1] - c, axis=1)
        if r.std() < 0.05 * r.mean() and 1.2 < r.mean() < 1.5:
            holes.append([round(float(c[0] - c_xy[0]), 3), round(float(c[1] - c_xy[1]), 3), round(float(2 * r.mean()), 2)])
    holes.sort()
    v = (m.vertices - origin) @ R.T
    mesh = trimesh.Trimesh(v, m.faces, process=False)
    zmin, zmax = float(v[:, 2].min()), float(v[:, 2].max())
    return mesh, {
        "label": label, "kind": "pcb",
        "w": round(float(hi[0] - lo[0]), 2), "h": round(float(hi[1] - lo[1]), 2), "pcb_t": pcb_t,
        "below": round(-zmin, 2), "above": round(zmax, 2), "holes": holes,
        "xy_extent": [round(float(x), 2) for x in (v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max())],
        "stl": stl.relative_to(ROOT).as_posix(), "step": find_step(stl), "stl_to_board": to_board(R, origin),
    }


def battery_14500():
    """2S 14500 pack: CAD length along +Y (wire at the high end), width X, height Z."""
    stl = find_stl("Battery-PC003")
    m = trimesh.load_mesh(stl)
    y0 = m.bounds[0][1]
    # body = where the section is the full width
    ys = np.arange(y0 + 0.05, m.bounds[1][1], 0.1)
    full = m.bounds[1][0] - m.bounds[0][0]
    y1 = y0
    for y in ys:
        s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        if s is None or np.ptp(s.vertices[:, 0]) < 0.9 * full:
            break
        y1 = y
    body_l = y1 - y0
    R = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)   # board X = CAD +Y (length), Y = -CAD X, Z = CAD Z
    c = np.array([(m.bounds[0][0] + m.bounds[1][0]) / 2, (y0 + y1) / 2, m.bounds[0][2]])
    v = (m.vertices - c) @ R.T
    mesh = trimesh.Trimesh(v, m.faces, process=False)
    # cross-section of the pack in the middle: rounded rectangle; corner radius = height of the
    # lowest point of the flat side face above the bottom
    s = m.section(plane_origin=[0, (y0 + y1) / 2, 0], plane_normal=[0, 1, 0])
    sv = np.asarray(s.vertices)
    sec_h = float(np.ptp(sv[:, 2]))
    side = sv[sv[:, 0] > sv[:, 0].max() - 0.05]
    corner_r = float(side[:, 2].min() - sv[:, 2].min())
    # cut the long wire for the preview: keep 12 mm past the body
    mesh = mesh.slice_plane([body_l / 2 + 12, 0, 0], [-1, 0, 0])
    return mesh, {"label": "Battery 14500 7.4 V PC003", "kind": "battery",
                  "w": round(float(body_l), 2), "h": round(float(full), 2),
                  "above": round(float(m.bounds[1][2] - m.bounds[0][2]), 2), "below": 0.0, "holes": [],
                  "wire_side": "+x",
                  "stl": stl.relative_to(ROOT).as_posix(), "step": find_step(stl), "stl_to_board": to_board(R, c),
                  # profile across the pack (board Y-Z): rounded rectangle w x h, corner radius r
                  "profile": {"w": round(float(full), 3), "h": round(sec_h, 3), "r": round(corner_r, 3)}}


def battery_aaa():
    """3x AAA box XA012: lies on its big flat face, turned so that the built-in slide switch
    (on the CAD bottom face) points up. Length (board X) = body only, the XH lead sticks out of
    one end (wire_side); the bed is centred on the body."""
    stl = find_stl("AAA Battery Case")
    m = trimesh.load_mesh(stl)
    b = m.bounds
    size = b[1] - b[0]
    order = np.argsort(size)          # smallest = height, largest = length
    z_ax, y_ax, x_ax = order[0], order[1], order[2]
    ex, ez = np.eye(3)[x_ax], -np.eye(3)[z_ax]            # upside down: switch up
    R = np.vstack([ex, np.cross(ez, ex), ez])
    c = (b[0] + b[1]) / 2
    c[z_ax] = b[1][z_ax]
    v = (m.vertices - c) @ R.T
    # body = where the section across the length is (nearly) the full width
    full = size[y_ax]
    xs = np.arange(v[:, 0].min() + 0.05, v[:, 0].max(), 0.1)
    mesh = trimesh.Trimesh(v, m.faces, process=False)
    body = [x for x in xs if (s := mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])) is not None
            and np.ptp(s.vertices[:, 1]) > 0.9 * full]
    x0, x1 = min(body), max(body)
    sh = (x0 + x1) / 2
    c = c + sh * ex
    v = (m.vertices - c) @ R.T
    mesh = trimesh.Trimesh(v, m.faces, process=False)
    wire = "+x" if v[:, 0].max() > (x1 - x0) / 2 + 1 else "-x"
    sw = v[v[:, 2] > v[:, 2].max() - 0.05]
    print(f"AAA body {x1 - x0:.1f} mm, cable {wire}, switch on top x {sw[:, 0].min():.1f}..{sw[:, 0].max():.1f}"
          f" y {sw[:, 1].min():.1f}..{sw[:, 1].max():.1f}")
    return mesh, {
        "label": "Battery box 3x AAA XA012", "kind": "battery",
        "w": round(float(x1 - x0), 2), "h": round(float(full), 2),
        "above": round(float(size[z_ax]), 2), "below": 0.0, "holes": [], "wire_side": wire,
        "stl": stl.relative_to(ROOT).as_posix(), "step": find_step(stl), "stl_to_board": to_board(R, c)}


def section_extent(m, axis, t):
    """(min, max) corner of the section of mesh m by the plane axis = t, or None."""
    n = np.eye(3)[axis]
    s = m.section(plane_origin=n * t, plane_normal=n)
    if s is None:
        return None
    v = np.asarray(s.vertices)
    return v.min(0), v.max(0)


def servo_9g():
    """9g servo PG001/PG002: in CAD the shaft points to -Z. Board frame: shaft up (+Z), X = body
    length (shaft at +x), Y across, Z = 0 at the underside of the mounting tabs (the tabs lie on
    the platform, the body hangs in a pocket below)."""
    stl = find_stl("Protection-PG002-PG001")
    parts = trimesh.load_mesh(stl).split(only_watertight=False)
    m = max(parts, key=lambda p: len(p.faces))              # case; the rest = screws and cable wires
    b = m.bounds
    ext = [(z, section_extent(m, 2, z)) for z in np.arange(b[0][2] + 0.05, b[1][2], 0.1)]
    ext = [(z, e) for z, e in ext if e]
    span = max(e[1][0] - e[0][0] for _, e in ext)
    tab = [z for z, e in ext if e[1][0] - e[0][0] > span - 0.05]
    tab_lo, tab_hi = min(tab) - 0.05, max(tab) + 0.05       # CAD z of the two tab faces
    body = [e for z, e in ext if z > tab_hi + 0.5]
    bx0, by0 = min(e[0][0] for e in body), min(e[0][1] for e in body)
    bx1, by1 = max(e[1][0] for e in body), max(e[1][1] for e in body)
    sh = [e for z, e in ext if z < b[0][2] + 2]             # shaft = the far (low z) end
    sx = (min(e[0][0] for e in sh) + max(e[1][0] for e in sh)) / 2
    sy = (min(e[0][1] for e in sh) + max(e[1][1] for e in sh)) / 2
    sd = max(e[1][0] - e[0][0] for e in sh)
    ex = np.array([-1.0, 0, 0]) if sx < (bx0 + bx1) / 2 else np.array([1.0, 0, 0])
    ez = np.array([0, 0, -1.0])
    R = np.vstack([ex, np.cross(ez, ex), ez])
    c = np.array([(bx0 + bx1) / 2, (by0 + by1) / 2, tab_hi])
    whole = trimesh.load_mesh(stl)
    v = (whole.vertices - c) @ R.T
    mesh = trimesh.Trimesh(v, whole.faces, process=False)
    wires = [p for p in parts if p is not m and np.ptp(p.vertices, axis=0).max() > 10]
    cable = None
    if wires:
        wv = (np.vstack([w.vertices for w in wires]) - c) @ R.T
        cable = {"side": "+x" if wv[:, 0].max() > 0 else "-x", "z": round(float(wv[:, 2].mean()), 2),
                 "y": round(float(wv[:, 1].mean()), 2)}
    s = R @ (np.array([sx, sy, tab_hi]) - c)
    return mesh, {
        "label": "Servo 9g PG001 / PG002", "kind": "servo",
        "w": round(float(bx1 - bx0), 2), "h": round(float(by1 - by0), 2),
        "below": round(float(b[1][2] - tab_hi), 2), "above": round(float(tab_hi - b[0][2]), 2), "holes": [],
        "tab": {"span": round(float(span), 2), "t": round(float(tab_hi - tab_lo), 2)},
        "shaft": {"x": round(float(s[0]), 2), "y": round(float(s[1]), 2), "d": round(float(sd), 2)},
        "cable": cable,
        "xy_extent": [round(float(x), 2) for x in (v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max())],
        "stl": stl.relative_to(ROOT).as_posix(), "step": find_step(stl), "stl_to_board": to_board(R, c)}


def motor_030():
    """030 motor LA024: can with two flats; in CAD the axis is Y with the shaft at -Y. Board frame:
    lies on a flat, X = axis with the shaft at +x, X = 0 in the middle of the can, Z = 0 on the flat."""
    stl = find_stl("030 Micro DC Motor with SH1.0-LA024")
    m = trimesh.load_mesh(stl)
    b = m.bounds
    size = b[1] - b[0]
    ext = [(y, section_extent(m, 1, y)) for y in np.arange(b[0][1] + 0.05, b[1][1], 0.1)]
    ext = [(y, e) for y, e in ext if e]
    can = [y for y, e in ext if e[1][0] - e[0][0] > 0.95 * size[0] and e[1][2] - e[0][2] > 0.95 * size[2]]
    y0, y1 = min(can) - 0.05, max(can) + 0.05
    # shaft diameter: the thin part in front of the can (the boss right at the can is wider)
    shaft_d = float(np.median([e[1][0] - e[0][0] for y, e in ext if y < y0]))
    flat_ax, round_ax = (0, 2) if size[0] < size[2] else (2, 0)
    ez = np.eye(3)[flat_ax]
    ex = np.array([0, -1.0, 0])
    R = np.vstack([ex, np.cross(ez, ex), ez])
    c = (b[0] + b[1]) / 2
    c[1] = (y0 + y1) / 2
    c[flat_ax] = b[0][flat_ax]
    v = (m.vertices - c) @ R.T
    mesh = trimesh.Trimesh(v, m.faces, process=False)
    return mesh, {
        "label": "Motor 030 LA024", "kind": "motor",
        "w": round(float(y1 - y0), 2), "h": round(float(size[round_ax]), 2),
        "below": 0.0, "above": round(float(size[flat_ax]), 2), "holes": [],
        "can": {"d": round(float(size[round_ax]), 2), "flats": round(float(size[flat_ax]), 2)},
        "shaft": {"d": round(float(shaft_d), 2), "len": round(float(y0 - b[0][1]), 2)},
        "rear": round(float(b[1][1] - y1), 2), "wire_side": "-x",
        "xy_extent": [round(float(x), 2) for x in (v[:, 0].min(), v[:, 1].min(), v[:, 0].max(), v[:, 1].max())],
        "stl": stl.relative_to(ROOT).as_posix(), "step": find_step(stl), "stl_to_board": to_board(R, c)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = {}
    if (OUT / "modules.json").exists():
        old = json.loads((OUT / "modules.json").read_text(encoding="utf-8"))
    data = {}
    items = [(k, (lambda k=k, a=a: pcb_module(k, *a))) for k, a in PCB_MODULES.items()]
    items += [("BAT", battery_14500), ("AAA", battery_aaa),
              ("SRV", servo_9g), ("MOT", motor_030)]
    for code, fn in items:
        mesh, info = fn()
        small = decimate(mesh)
        small.export(OUT / f"{code}.stl")
        info["preview"] = f"{code}.stl"
        if "step_to_board" in old.get(code, {}):          # from scripts/align_step.py
            info["step_to_board"] = old[code]["step_to_board"]
        data[code] = info
        print(f"{code:4s} {info['label']:32s} {info['w']:6.2f} x {info['h']:6.2f}  below {info['below']:5.2f}"
              f"  above {info['above']:5.2f}  holes {info['holes']}  preview {len(small.faces)} triangles")
    (OUT / "modules.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    motor_standing_preview()
    servo_horn_previews()


# servo horns of the 9g servo in the Bambu CAD (laid out flat beside the servo, hub up): file name part
# -> preview mesh; the number is the choice ServoHorn of the receiver
SERVO_HORNS = {"1": ("line arm", "SRV_horn_straight.stl"), "2": ("cross arm", "SRV_horn_cross.stl"),
               "3": ("half arm1", "SRV_horn_single.stl")}


def servo_horn_previews():
    """Preview meshes of the servo horns in the frame of the servo (SRV.stl): turned over, the hub on
    the shaft (x, y from modules.json), the hub socket over the whole shaft (the shaft top at the
    bottom of the horn plate), the arm along x."""
    data = json.loads((OUT / "modules.json").read_text(encoding="utf-8"))
    srv = data["SRV"]
    top = srv["above"]                                   # shaft tip above the underside of the tabs
    horns = {}
    for k, (pattern, name) in SERVO_HORNS.items():
        m = trimesh.load_mesh(find_stl(pattern))
        z0, z1 = m.bounds[0][2], m.bounds[1][2]
        # the hub = the part above the plate: the plate is the widest section, the hub much smaller
        zs = np.arange(z0 + 0.05, z1, 0.05)
        areas = [m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]) for z in zs]
        areas = [s.to_2D()[0].area if s is not None else 0.0 for s in areas]
        big = max(areas)
        plate_top = max(z for z, a in zip(zs, areas) if a > 0.5 * big)
        hub = m.slice_plane([0, 0, plate_top + 0.1], [0, 0, 1])
        hx, hy = (hub.bounds[0][:2] + hub.bounds[1][:2]) / 2
        hub_h = z1 - plate_top
        # turn over (x, y, z) -> (x, -y, -z): the hub points down onto the shaft
        v = m.vertices - [hx, hy, z1]
        v = v * [1, -1, -1] + [srv["shaft"]["x"], srv["shaft"]["y"], top - hub_h]
        out = trimesh.Trimesh(v, m.faces[:, ::-1], process=False)
        out.export(OUT / name)
        horns[k] = name
        print(f"{name}: {np.ptp(v[:, 0]):.1f} x {np.ptp(v[:, 1]):.1f} mm, hub {hub_h:.2f} mm, z {v[:, 2].min():.2f}..{v[:, 2].max():.2f}")
    srv["horns"] = horns
    (OUT / "modules.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


MOT_WIRES_FROM = 23.0       # the free wires of the 030 motor start this far behind the middle of the can


def motor_standing_preview():
    """Preview mesh of the standing motor on the receiver (MOT_standing.stl): MOT.stl without the free
    wires, which would stick through the board (in reality they bend towards the cable window)."""
    import trimesh
    m = trimesh.load_mesh(OUT / "MOT.stl")
    keep = m.vertices[m.faces][:, :, 0].min(axis=1) > -MOT_WIRES_FROM
    m.update_faces(keep)
    m.remove_unreferenced_vertices()
    m.export(OUT / "MOT_standing.stl")
    data = json.loads((OUT / "modules.json").read_text(encoding="utf-8"))
    data["MOT"]["preview_standing"] = "MOT_standing.stl"
    (OUT / "modules.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"MOT_standing.stl: {len(m.faces)} triangles, x from {m.bounds[0][0]:.2f} mm")


if __name__ == "__main__":
    main()
