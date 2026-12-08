"""Takes the data of the sound module from the CyberBrickSound project into resources/sound/.

The CyberBrickSound project is looked for in the sibling folder (../CyberBrickSound); another path can
be given:
    python scripts/import_sound.py [path/to/CyberBrickSound] [--no-3d]
--meshes-only makes only the local meshes (*.stl) and leaves the data files in git as they are
(used by scripts/prepare_previews.py).

It writes (the files in resources/sound are not edited by hand; after a change of the shield or the
speaker box just run the script again and the changes show in git diff):
  shield.json       from hardware/shield/shield.kicad_pcb: board outline, mounting holes, components
                    (position, side, outline from the courtyard), connectors J1 (input S, V, G),
                    J2 (speaker), sockets J3 and J4 and from them the ESP32-S3-Zero board with USB-C;
                    with the 3D export also the heights of the components above and below the board
  speaker_box.json  from hardware/speaker_box/speaker_box.scad: sizes of the 15 and 30 ml speaker box,
                    cap, cable hole (the same formulas as in OpenSCAD)
  SOURCE.md         where the data comes from, CyberBrickSound commit hash, date, licence
  *.stl             local only (ignored by git): the shield from KiCad (kicad-cli, .step models) with the
                    ESP32-S3-Zero board, the speaker boxes and the cap copied from hardware/speaker_box

ESP32-S3-Zero: the STEP model from Waveshare is downloaded by hand to resources/sound/ESP32-S3-Zero_v2.stp
(link ZERO_URL, ignored by git). When it is there, it is converted to a mesh by kicad-cli and put into
shield.stl at its place in the sockets; without it the shield has no Zero.

Frame (mm): origin in the centre of the four mounting holes, x to the right, y up (looking at the shield
from the top), z = 0 the underside of the shield board. KiCad has y down, here it is flipped.

The Zero board is not drawn in KiCad (it sits in the sockets J3 and J4). Its position comes from the
sockets: the socket end with pin 1 (5V, GND, 3V3 on the Zero) is the USB-C side. The bottom of the Zero
board is above the sockets by the plastic of its own pin header (2.5 mm, as in fab/shield_3d_check.md in
CyberBrickSound). The Boot and Reset buttons are on the Zero next to the USB-C (docs/shield-pcb.md);
their exact position is not in the data: a band at the USB-C (approximate).
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "resources" / "sound"


def find_kicad():
    """kicad-cli and the folder of the KiCad 3D models: KICAD_DIR, the usual install folder of Windows
    or macOS, or kicad-cli on the PATH (Linux). (None, None) when KiCad is not installed."""
    mac = Path("/Applications/KiCad/KiCad.app/Contents")
    places = [Path(os.environ["KICAD_DIR"])] if "KICAD_DIR" in os.environ else []
    places += [Path(r"C:\Program Files\KiCad"), mac]
    for d in places:
        for cli, models in ((d / "bin" / "kicad-cli.exe", d / "share" / "kicad" / "3dmodels"),
                            (d / "MacOS" / "kicad-cli", d / "SharedSupport" / "3dmodels")):
            if cli.exists():
                return cli, models
    cli = shutil.which("kicad-cli")
    if cli:
        return Path(cli), Path("/usr/share/kicad/3dmodels")
    return None, None

# ESP32-S3-Zero (Waveshare) and its sockets: values of CyberBrickSound tools/shield_layout.py
ZERO_W, ZERO_H, ZERO_T = 18.0, 23.5, 1.6      # board of the Zero (the Waveshare STEP model)
SOCKET_H = 8.5                                 # female header body height
ZERO_HEADER = 2.5                              # plastic of the Zero's own pin header, sitting on the sockets
USB_W, USB_H, USB_OVER = 9.0, 3.3, 1.2         # USB-C receptacle: width, height, overhang past the board edge (STEP)
ZERO_STEP = OUT / "ESP32-S3-Zero_v2.stp"
ZERO_URL = "https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero_v2-138eb3753cf14afa3252058c380ca416.stp"
BUTTON_BAND = 7.0                              # Boot / Reset lie within this distance from the USB edge (approx.)


# --- KiCad s-expressions ----------------------------------------------------------------------------

def parse_sexpr(text):
    tokens = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', text)
    stack = [[]]
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            done = stack.pop()
            stack[-1].append(done)
        elif t.startswith('"'):
            stack[-1].append(t[1:-1])
        else:
            stack[-1].append(t)
    return stack[0][0]


def items(node, name):
    return [n for n in node if isinstance(n, list) and n and n[0] == name]


def item(node, name):
    found = items(node, name)
    return found[0] if found else None


def nums(node):
    return [float(v) for v in node[1:] if isinstance(v, str) and re.fullmatch(r"-?\d+(\.\d+)?", v)]


def arc_points(a, m, b, n=8):
    """Points of the arc a -> m -> b (circle through three points), without a."""
    (ax, ay), (mx, my), (bx, by) = a, m, b
    d = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
    ux = ((ax * ax + ay * ay) * (my - by) + (mx * mx + my * my) * (by - ay) + (bx * bx + by * by) * (ay - my)) / d
    uy = ((ax * ax + ay * ay) * (bx - mx) + (mx * mx + my * my) * (ax - bx) + (bx * bx + by * by) * (mx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0, am, a1 = (math.atan2(y - uy, x - ux) for x, y in (a, m, b))

    def norm(v):
        return (v - a0) % (2 * math.pi)
    sweep = norm(a1) if norm(am) < norm(a1) else norm(a1) - 2 * math.pi
    return [(ux + r * math.cos(a0 + sweep * k / n), uy + r * math.sin(a0 + sweep * k / n)) for k in range(1, n + 1)]


def outline(pcb):
    """Edge.Cuts segments chained into one closed polygon (KiCad coordinates)."""
    segs = []
    for kind in ("gr_line", "gr_arc"):
        for g in items(pcb, kind):
            if item(g, "layer")[1] != "Edge.Cuts":
                continue
            a, b = tuple(nums(item(g, "start"))), tuple(nums(item(g, "end")))
            pts = arc_points(a, tuple(nums(item(g, "mid"))), b) if kind == "gr_arc" else [b]
            segs.append((a, pts))
    for g in items(pcb, "gr_rect"):
        if item(g, "layer")[1] == "Edge.Cuts":
            (x0, y0), (x1, y1) = nums(item(g, "start")), nums(item(g, "end"))
            return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    poly = [segs[0][0]] + segs[0][1]
    rest = segs[1:]
    while rest:
        end = poly[-1]
        for i, (a, pts) in enumerate(rest):
            if math.dist(a, end) < 1e-3:
                poly += pts
                break
            if math.dist(pts[-1], end) < 1e-3:          # segment drawn the other way
                rev = ([a] + pts)[::-1]
                poly += rev[1:]
                break
        else:
            raise ValueError("Edge.Cuts is not one closed outline")
        rest.pop(i)
    return poly[:-1] if math.dist(poly[0], poly[-1]) < 1e-3 else poly


def to_board(fp_at, lx, ly):
    """Footprint-local point to KiCad board coordinates (y down, rotation counter-clockwise on screen)."""
    x, y = fp_at[0], fp_at[1]
    r = math.radians(fp_at[2] if len(fp_at) > 2 else 0.0)
    return (x + lx * math.cos(r) + ly * math.sin(r), y - lx * math.sin(r) + ly * math.cos(r))


def footprints(pcb):
    out = {}
    for fp in items(pcb, "footprint"):
        ref = next((p[2] for p in items(fp, "property") if p[1] == "Reference"), None)
        if not ref:
            continue
        at = nums(item(fp, "at"))
        side = "top" if item(fp, "layer")[1] == "F.Cu" else "bottom"
        pts = []
        for kind in ("fp_line", "fp_rect", "fp_poly", "fp_circle", "fp_arc"):
            for g in items(fp, kind):
                lay = item(g, "layer")
                if not lay or not lay[1].endswith("CrtYd"):
                    continue
                if kind == "fp_poly":
                    loc = [tuple(nums(p)) for p in item(g, "pts")[1:] if p[0] == "xy"]
                elif kind == "fp_circle":
                    (cx, cy), (ex, ey) = nums(item(g, "center")), nums(item(g, "end"))
                    rr = math.hypot(ex - cx, ey - cy)
                    loc = [(cx - rr, cy - rr), (cx + rr, cy + rr), (cx - rr, cy + rr), (cx + rr, cy - rr)]
                else:
                    loc = [tuple(nums(item(g, "start"))), tuple(nums(item(g, "end")))]
                    if kind == "fp_rect":
                        loc += [(loc[0][0], loc[1][1]), (loc[1][0], loc[0][1])]
                pts += [to_board(at, *p) for p in loc]
        pads = {}
        for pad in items(fp, "pad"):
            pat = nums(item(pad, "at"))
            drill = item(pad, "drill")
            pads.setdefault(pad[1], []).append({"xy": to_board(at, pat[0], pat[1]),
                                                "drill": nums(drill)[0] if drill and nums(drill) else None,
                                                "kind": pad[2]})
        out[ref] = {"footprint": fp[1], "side": side, "at": at, "courtyard": pts, "pads": pads,
                    "value": next((p[2] for p in items(fp, "property") if p[1] == "Value"), "")}
    return out


# --- shield ------------------------------------------------------------------------------------------

def shield_data(src, do_3d):
    pcb_path = src / "hardware" / "shield" / "shield.kicad_pcb"
    pcb = parse_sexpr(pcb_path.read_text(encoding="utf-8"))
    thick = nums(item(item(pcb, "general"), "thickness"))[0]
    fps = footprints(pcb)
    holes = [(ref, f["pads"][""][0]) for ref, f in sorted(fps.items()) if ref.startswith("MH") and "" in f["pads"]]
    cx = sum(p["xy"][0] for _, p in holes) / len(holes)
    cy = sum(p["xy"][1] for _, p in holes) / len(holes)

    def fr(pt):                                  # KiCad -> our frame
        return [round(pt[0] - cx, 3), round(cy - pt[1], 3)]

    def bbox(pts):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return [round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)]

    poly = [fr(p) for p in outline(pcb)]
    bb = bbox(poly)

    def edge_of(box):
        """Board edge nearest to a part (where a connector opens): left, right, bottom or top."""
        d = {"left": box[0] - bb[0], "right": bb[2] - box[2], "bottom": box[1] - bb[1], "top": bb[3] - box[3]}
        return min(d, key=d.get)

    parts = {}
    for ref, f in sorted(fps.items()):
        if ref.startswith("MH"):
            continue
        cyd = bbox([fr(p) for p in f["courtyard"]]) if f["courtyard"] else None
        parts[ref] = {"footprint": f["footprint"], "value": f["value"], "side": f["side"],
                      "x": fr(f["at"])[0], "y": fr(f["at"])[1], "rot": f["at"][2] if len(f["at"]) > 2 else 0.0,
                      "courtyard": cyd}
    # Zero: between the sockets J3 and J4; pin 1 of the sockets is at its USB-C end
    p1 = [fr(fps[j]["pads"]["1"][0]["xy"]) for j in ("J3", "J4")]
    p9 = [fr(fps[j]["pads"]["9"][0]["xy"]) for j in ("J3", "J4")]
    zc = [round((p1[0][0] + p1[1][0] + p9[0][0] + p9[1][0]) / 4, 3), round((p1[0][1] + p1[1][1] + p9[0][1] + p9[1][1]) / 4, 3)]
    axis = (p1[0][0] - p9[0][0], p1[0][1] - p9[0][1])          # towards the USB end
    if abs(axis[1]) >= abs(axis[0]):
        usb_dir = "top" if axis[1] > 0 else "bottom"
        zw, zh = ZERO_W, ZERO_H
    else:
        usb_dir = "right" if axis[0] > 0 else "left"
        zw, zh = ZERO_H, ZERO_W
    zbox = [round(zc[0] - zw / 2, 3), round(zc[1] - zh / 2, 3), round(zc[0] + zw / 2, 3), round(zc[1] + zh / 2, 3)]
    z0 = thick + SOCKET_H + ZERO_HEADER
    usb_edge = {"top": (zc[0], zbox[3]), "bottom": (zc[0], zbox[1]), "left": (zbox[0], zc[1]), "right": (zbox[2], zc[1])}[usb_dir]
    band = {"top": [zbox[0], zbox[3] - BUTTON_BAND, zbox[2], zbox[3]], "bottom": [zbox[0], zbox[1], zbox[2], zbox[1] + BUTTON_BAND],
            "left": [zbox[0], zbox[1], zbox[0] + BUTTON_BAND, zbox[3]], "right": [zbox[2] - BUTTON_BAND, zbox[1], zbox[2], zbox[3]]}[usb_dir]
    data = {
        "frame": "mm; origin = centre of the four mounting holes, x right, y up (seen from above), z = 0 bottom of the shield board",
        "board": {"outline": poly, "bbox": bb, "w": round(bb[2] - bb[0], 3), "h": round(bb[3] - bb[1], 3), "thickness": thick},
        "holes": [{"ref": ref, "x": fr(p["xy"])[0], "y": fr(p["xy"])[1], "d": p["drill"]} for ref, p in holes],
        "connectors": {
            "J1": {"what": "input S, V, G (servo cable to receiver port S4)", "x": parts["J1"]["x"], "y": parts["J1"]["y"],
                   "courtyard": parts["J1"]["courtyard"], "opens_to": edge_of(parts["J1"]["courtyard"])},
            "J2": {"what": "speaker, JST SH 1.0 mm 2-pin", "x": parts["J2"]["x"], "y": parts["J2"]["y"],
                   "courtyard": parts["J2"]["courtyard"], "opens_to": edge_of(parts["J2"]["courtyard"])},
        },
        "power_led": {"ref": "LED1", "x": parts["LED1"]["x"], "y": parts["LED1"]["y"],
                      "note": "red power LED on the shield, beside the Zero (visible from above)"},
        "zero": {"what": "ESP32-S3-Zero in the sockets J3 and J4 (not drawn in KiCad)", "bbox": zbox, "z_bottom": round(z0, 3),
                 "z_top": round(z0 + ZERO_T, 3), "usb_c": {"edge": usb_dir, "x": round(usb_edge[0], 3), "y": round(usb_edge[1], 3),
                 "w": USB_W, "h": USB_H, "overhang": USB_OVER, "z_centre": round(z0 + ZERO_T + USB_H / 2, 3)},
                 "buttons_zone": band, "rgb_led": "status RGB LED on the top face of the Zero",
                 "model": ZERO_STEP.name if ZERO_STEP.exists() else None,
                 "approx": "the Zero board and USB-C from the Waveshare STEP model; the Boot / Reset zone is approximate"},
        "parts": parts,
    }
    if do_3d:
        stl = OUT / "shield.stl"
        h = export_shield_stl(pcb_path, stl, cx, cy, zbox, z0, usb_dir)
        if h:
            data["heights"] = h
    return data


def zero_mesh(cli, zbox, z0, usb_dir):
    """Mesh of the ESP32-S3-Zero from the Waveshare STEP (converted by kicad-cli through a board with
    only this model) with the plastic of its pin headers, placed in the shield frame: the board over
    zbox, its bottom at z0 (headers below it, on the sockets), the USB-C towards usb_dir. None when
    the STEP is missing."""
    if not ZERO_STEP.exists():
        print(f"Zero model missing ({ZERO_STEP.name}, download from {ZERO_URL}), shield without the Zero")
        return None
    import numpy as np
    import trimesh
    pcb = (
        '(kicad_pcb (version 20240108) (generator "pcbnew") (generator_version "8.0")\n'
        ' (general (thickness 1.6) (legacy_teardrops no)) (paper "A4")\n'
        ' (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (37 "F.SilkS" user "F.Silkscreen") (44 "Edge.Cuts" user))\n'
        ' (setup (pad_to_mask_clearance 0)) (net 0 "")\n'
        ' (footprint "Zero" (layer "F.Cu") (at 0 0)\n'
        '  (property "Reference" "Z1" (at 0 0 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
        '  (property "Value" "Zero" (at 0 0 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
        '  (attr smd)\n'
        f'  (model "{ZERO_STEP.as_posix()}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0))))\n'
        ' (gr_rect (start -60 -60) (end 60 60) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts")))\n')
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "zero.kicad_pcb"
        raw = Path(tmp) / "zero.stl"
        src.write_text(pcb, encoding="utf-8")
        subprocess.run([str(cli), "pcb", "export", "stl", "-f", "--no-board-body", "-o", str(raw), str(src)],
                       check=True, capture_output=True)
        m = trimesh.load_mesh(raw)
    # the board of the Zero = the part with the largest footprint; the USB-C sticks out at its +y end
    board = max(m.split(only_watertight=False), key=lambda b: (b.bounds[1][0] - b.bounds[0][0]) * (b.bounds[1][1] - b.bounds[0][1]))
    (bx0, by0, bz0), (bx1, by1, _) = board.bounds
    m.apply_translation([-(bx0 + bx1) / 2, -(by0 + by1) / 2, -bz0])
    # the plastic of the Zero's own pin headers (not in the STEP): two rows of 9 pins, 15.24 mm apart,
    # centred along the board (pin 1 is 1.59 mm from the USB end), ZERO_HEADER high, under the board
    rows = [trimesh.creation.box(extents=[2.54, 9 * 2.54, ZERO_HEADER]) for _ in (-1, 1)]
    for sx, r in zip((-1, 1), rows):
        r.apply_translation([sx * 15.24 / 2, 0.0, -ZERO_HEADER / 2])
    m = trimesh.util.concatenate([m] + rows)
    turn = {"top": 0.0, "left": 90.0, "bottom": 180.0, "right": -90.0}[usb_dir]
    if turn:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(turn), [0, 0, 1]))
    m.apply_translation([(zbox[0] + zbox[2]) / 2, (zbox[1] + zbox[3]) / 2, z0])
    return m


def export_shield_stl(pcb_path, stl, cx, cy, zbox=None, z0=None, usb_dir="top"):
    """STL of the shield with the parts (kicad-cli, .wrl models replaced by .step like the project's own
    tools/make_shield_3d_kicad.py), placed in our frame, with the ESP32-S3-Zero in its sockets when its
    STEP is there; returns the heights of the parts (without the Zero)."""
    cli, models = find_kicad()
    if cli is None:
        print("kicad-cli not found (KiCad not installed, or set KICAD_DIR), shield STL left out")
        return None
    models = models.as_posix()
    text = pcb_path.read_text(encoding="utf-8").replace('.wrl"', '.step"')
    for v in ("KICAD6_3DMODEL_DIR", "KICAD7_3DMODEL_DIR", "KICAD8_3DMODEL_DIR", "KICAD9_3DMODEL_DIR"):
        text = text.replace("${%s}" % v, models)
    import trimesh
    with tempfile.TemporaryDirectory() as tmp:
        pcb = Path(tmp) / "shield.kicad_pcb"
        raw = Path(tmp) / "shield.stl"
        pcb.write_text(text, encoding="utf-8")
        subprocess.run([str(cli), "pcb", "export", "stl", "-f", "--subst-models", "--user-origin", f"{cx}x{cy}mm",
                        "-o", str(raw), str(pcb)], check=True, capture_output=True)
        m = trimesh.load_mesh(raw)
    # put the bottom of the board at z = 0: the board body is the largest flat part, its bottom is the most
    # common lowest z of the board area; KiCad puts the board bottom at z = 0 already, check the bounds
    stl.parent.mkdir(parents=True, exist_ok=True)
    lo, hi = m.bounds
    zm = zero_mesh(cli, zbox, z0, usb_dir) if zbox is not None else None
    (trimesh.util.concatenate([m, zm]) if zm is not None else m).export(stl)
    if zm is not None:
        print(f"  Zero from STEP put into shield.stl: z {zm.bounds[0][2]:.2f} .. {zm.bounds[1][2]:.2f} mm")
    return {"stl_bounds": [[round(v, 3) for v in lo], [round(v, 3) for v in hi]],
            "parts_top_z": round(float(hi[2]), 3), "parts_bottom_z": round(float(lo[2]), 3),
            "note": "from the KiCad STL of the shield with its parts (without the Zero); z = 0 bottom of the board"}


# --- speaker box -------------------------------------------------------------------------------------

def scad_values(text):
    """Top-level numeric assignments of the OpenSCAD file."""
    vals = {}
    for m in re.finditer(r"^([a-z_][a-z0-9_]*)\s*=\s*([-0-9.]+)\s*;", text, re.M):
        vals[m.group(1)] = float(m.group(2))
    return vals


def boxes_from_3mf(path, names):
    """The speaker box STLs are local only in CyberBrickSound (a download of the repository has none);
    the same meshes are in its speaker_box.3mf, centred there. Sorted by height: the cap, 15 ml, 30 ml;
    each is put on z = 0, centred in x and y (the STLs differ by 0.04 mm, enough for the preview)."""
    import trimesh
    scene = trimesh.load(path)
    meshes = sorted(scene.dump(), key=lambda m: m.extents[2])
    if len(meshes) != 3:
        print(f"  {path.name}: {len(meshes)} bodies instead of 3, speaker box meshes left out")
        return
    for name, m in zip((names[2], names[1], names[0]), meshes):
        lo, hi = m.bounds
        m.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
        m.export(OUT / name)
        print(f"  {name} from {path.name}")


def speaker_box_data(src):
    d = src / "hardware" / "speaker_box"
    v = scad_values((d / "speaker_box.scad").read_text(encoding="utf-8"))
    pi = math.pi
    speaker_vol = pi * (v["magnet_d"] / 2) ** 2 * v["speaker_h"] * 0.6 + pi * (v["basket_d"] / 2) ** 2 * v["speaker_h"] * 0.4
    inner_d = v["basket_d"] + 0.6
    outer_d = 2 * (v["thread_r"] - v["thread_depth"])
    cb_h = v["rim_t"] - v["rim_proud"]
    cap_d = 2 * (v["thread_r"] + v["thread_gap"] + v["cap_wall"])
    cap_h = v["cap_top"] + v["thread_len"]
    boxes = {}
    for ml in (15, 30):
        inner_h = max(v["speaker_h"] - v["rim_t"] + 3, (ml * 1000 + speaker_vol) / (pi * (inner_d / 2) ** 2))
        total_h = v["bottom"] + inner_h + cb_h
        boxes[str(ml)] = {"outer_d": round(outer_d, 3), "thread_d": round(2 * v["thread_r"], 3), "total_h": round(total_h, 3),
                          "with_cap_h": round(total_h + v["rim_proud"] + cap_h, 3),
                          "cable_hole": {"z": round(total_h - v["thread_len"] - v["cable_hole_drop"], 3),
                                         "d": v["cable_hole_d"], "direction": "+x (through the wall, one side)"}}
    data = {
        "frame": "mm; box standing on its bottom, z = 0 the bottom, axis of the cylinder at x = y = 0",
        "speaker": {"rim_d": v["rim_d"], "depth": v["speaker_h"], "note": "40 mm speaker, face up in the top of the box"},
        "boxes_ml": boxes,
        "cap": {"d": round(cap_d, 3), "h": round(cap_h, 3), "opening_d": v["cap_opening_d"]},
        "scad_values": v,
    }
    names = ("speaker_box_30ml.stl", "speaker_box_15ml.stl", "speaker_box_cap.stl")
    for name in names:
        if (d / name).exists():
            shutil.copyfile(d / name, OUT / name)
    if not all((d / n).exists() for n in names) and (d / "speaker_box.3mf").exists():
        boxes_from_3mf(d / "speaker_box.3mf", names)
    try:
        import trimesh
        for ml in ("15", "30"):
            f = OUT / f"speaker_box_{ml}ml.stl"
            if f.exists():
                ext = trimesh.load_mesh(f).extents
                data["boxes_ml"][ml]["stl_extents"] = [round(float(e), 2) for e in ext]
    except ImportError:
        pass
    return data


# --- source info -------------------------------------------------------------------------------------

def git(src, *args):
    return subprocess.run(["git", "-C", str(src), *args], capture_output=True, text=True).stdout.strip()


def source_md(src):
    head = git(src, "log", "-1", "--format=%H %ad %s", "--date=short")
    dirty = git(src, "status", "--porcelain", "--", "hardware")
    remote = git(src, "remote", "get-url", "origin")
    if remote.startswith("https://github.com/"):
        remote = remote[:-4] if remote.endswith(".git") else remote
    h, d, *subj = head.split(" ", 2) if head else ("?", "?", "")
    lines = [
        "# Sound module data",
        "",
        f"Taken by `scripts/import_sound.py` on {date.today().isoformat()} from the `CyberBrickSound` project"
        + (f" ({remote})" if remote else "") + ".",
        "",
        f"- commit `{h[:12]}` ({d}): {subj[0] if subj else ''}",
        "- changes in the hardware folder against the commit: " + ("yes, careful (the working copy was taken)" if dirty else "none"),
        "- sources: `hardware/shield/shield.kicad_pcb`, `hardware/speaker_box/speaker_box.scad` and the speaker box STL",
        "",
        "Licence: the hardware of the CyberBrickSound project is under **CERN-OHL-S-2.0** (strongly reciprocal), full",
        "text in `LICENSE_HARDWARE` of this project. The dimensions and meshes taken stay under this licence.",
        "",
        "The files are not edited by hand: after a change of the shield or the speaker box run the script again. Values",
        "that are not in the data (clearances, position of the Boot / Reset buttons on the Zero) belong to the PARAMS",
        "of the platform.",
        "",
        "In git are `shield.json`, `speaker_box.json` and this file. The meshes (`*.stl`) are local only, made by",
        "this script (the shield STL needs KiCad 10 with kicad-cli).",
    ]
    return "\n".join(lines) + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    do_3d = "--no-3d" not in sys.argv
    meshes_only = "--meshes-only" in sys.argv     # only the local meshes, the data in git stay as they are
    src = Path(args[0]) if args else ROOT.parent / "CyberBrickSound"
    if not (src / "hardware" / "shield" / "shield.kicad_pcb").exists():
        sys.exit(f"CyberBrickSound project not found: {src}")
    OUT.mkdir(parents=True, exist_ok=True)
    shield = shield_data(src, do_3d)
    box = speaker_box_data(src)
    if meshes_only:
        print(f"meshes made in {OUT}, data files left as they are")
        return
    (OUT / "shield.json").write_text(json.dumps(shield, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "speaker_box.json").write_text(json.dumps(box, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "SOURCE.md").write_text(source_md(src), encoding="utf-8")
    b = shield["board"]
    z = shield["zero"]
    print(f"shield: {b['w']} x {b['h']} x {b['thickness']} mm, holes {[(h['x'], h['y'], h['d']) for h in shield['holes']]}")
    print(f"  J1 out: {shield['connectors']['J1']['opens_to']}, J2 out: {shield['connectors']['J2']['opens_to']}, "
          f"USB-C Zero: {z['usb_c']['edge']}, Zero {z['bbox']} z {z['z_bottom']}..{z['z_top']}")
    if "heights" in shield:
        print(f"  shield components z {shield['heights']['parts_bottom_z']} .. {shield['heights']['parts_top_z']} mm")
    for ml, bx in box["boxes_ml"].items():
        print(f"speaker box {ml} ml: diameter {bx['outer_d']} (thread {bx['thread_d']}), height {bx['total_h']}, with cap {bx['with_cap_h']}, "
              f"cable hole z {bx['cable_hole']['z']}" + (f", STL {bx.get('stl_extents')}" if bx.get("stl_extents") else ""))
    print(f"output: {OUT}")


if __name__ == "__main__":
    main()
