#!/usr/bin/env python3
"""
Generate EasyEDA Pro (.epro) project files for the 220mm heated bed PCB.

This produces ZIP files (.epro) that can be opened directly in EasyEDA Pro.
The format is based on EasyEDA Standard/Pro JSON documentation.

Outputs:
  Core-RTheta-Heated-Bed-220mm.epro            (v3.0.0 — current design)
  versions/v1.0.0/Core-RTheta-Heated-Bed-220mm.epro
  versions/v2.0.0/Core-RTheta-Heated-Bed-220mm.epro
  versions/v3.0.0/Core-RTheta-Heated-Bed-220mm.epro

Usage: python generate_epro.py
"""

import math
import json
import os
import zipfile
import io
import hashlib
import time
import random

# ── Design parameters (2oz variant — recommended) ──────────────────

BOARD_R = 110.0          # mm
BOARD_D = 220.0
EDGE_CLR = 2.0
MOUNT_BCD = 200.0
MOUNT_DRILL = 3.2
MOUNT_PAD_R = 3.0
INNER_R = 10.0
OUTER_R = 90.0
TRACE_W = 1.0
TRACE_SP = 0.6
PITCH = TRACE_W + TRACE_SP  # 1.6
A_SPIRAL = PITCH / (2 * math.pi)
C_PAD_R = 8.0          # centre pad radius
TH_GAP = 0.4           # thermistor pad half-gap
TH_SIZE = 1.5
HATCH_TW = 0.5
HATCH_GRID = 2.5
HATCH_INNER_R = 0.0          # balancing hatch fills to the board centre
HATCH_OUTER_R = 109.0        # ... and to 2.0 mm inside the 110 mm board edge (0.5 mm edge-clearance rule + rect half-width)        # ... and to 0.5 mm from the 110 mm board edge
HATCH_HOLE_CLEAR = 4.5       # copper clearance around the 4 M3 mounting holes
CONN_PAD_R = 3.0

# TH trace routing (matches the KiCad-validated board)
TH_TRACE_W = 1.0       # TH+/TH- trace width on F.Cu
TH_FAN_Y = 92.0        # y where the traces fan out (beyond the hatch ring r=90)
TH_ZONE_X = 8.0        # edge solder-zone centre x offset
TH_ZONE_Y = 100.0      # edge solder-zone centre y
TH_ZONE_R = 4.0        # edge solder-zone radius (Ø8 mm)
TH_LABEL_X = 14.0      # silk label offset
TH_LABEL_Y = 104.0

# EasyEDA uses 10-mil units internally. 1 mm = 3.937007874 10-mil units.
SCALE = 3.937007874

# Canvas centre in mm — the board is centred in the canvas
CX = 120.0
CY = 120.0


def mm_to_u(mm):
    """Convert mm to EasyEDA 10-mil units."""
    return round(mm * SCALE, 1)


def make_shape_id():
    """Generate a unique shape ID like EasyEDA does."""
    chars = 'abcdefghijklmnopqrstuvwxyz0123456789'
    return 'g' + ''.join(random.choice(chars) for _ in range(6))


# ── Spiral point generation ───────────────────────────────────────

def spiral_points(r0, r1, a, n=3000):
    pts = []
    t0 = r0 / a
    t1 = r1 / a
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        r = a * t
        x = CX + r * math.cos(t)
        y = CY - r * math.sin(t)
        pts.append((x, y))
    return pts


# ── Shape string builders ─────────────────────────────────────────

def track_shape(points_mm, width_mm, layer, net="", id_str=None):
    """Build TRACK shape string."""
    if id_str is None:
        id_str = make_shape_id()
    w = mm_to_u(width_mm)
    pts_str = ' '.join(f"{mm_to_u(x)} {mm_to_u(y)}" for x, y in points_mm)
    return f"TRACK~{w}~{layer}~{net}~{pts_str}~{id_str}"


def circle_shape(cx, cy, r, stroke_w, layer, net="", id_str=None):
    """Build CIRCLE shape string."""
    if id_str is None:
        id_str = make_shape_id()
    return f"CIRCLE~{mm_to_u(cx)}~{mm_to_u(cy)}~{mm_to_u(r)}~{mm_to_u(stroke_w)}~{layer}~~{net}~{id_str}"


def rect_shape(cx, cy, w, h, layer, id_str=None):
    """Build RECT shape string (filled copper rectangle for pads/graphics)."""
    if id_str is None:
        id_str = make_shape_id()
    x = mm_to_u(cx - w / 2)
    y = mm_to_u(cy - h / 2)
    wu = mm_to_u(w)
    hu = mm_to_u(h)
    return f"RECT~{x}~{y}~{wu}~{hu}~{layer}~~{id_str}"


def pad_shape(cx, cy, w, h, layer, net, num, hole_r=0, rotation=0, shape="ELLIPSE"):
    """Build PAD shape string."""
    id_str = make_shape_id()
    w_u = mm_to_u(w)
    h_u = mm_to_u(h)
    cx_u = mm_to_u(cx)
    cy_u = mm_to_u(cy)
    hole_u = mm_to_u(hole_r) if hole_r > 0 else 0
    plated = "Y" if hole_r > 0 else "N"
    return f"PAD~{shape}~{cx_u}~{cy_u}~{w_u}~{h_u}~{layer}~{net}~{num}~{hole_u}~~~{mm_to_u(rotation)}~{id_str}~{hole_u}~{mm_to_u(cx)} {mm_to_u(cy - hole_r)} {mm_to_u(cx)} {mm_to_u(cy + hole_r)}~{plated}"


def text_shape(x, y, text_str, size, layer, rotation=0, font_size=None):
    """Build TEXT shape string."""
    id_str = make_shape_id()
    x_u = mm_to_u(x)
    y_u = mm_to_u(y)
    if font_size is None:
        font_size = size
    return f"TEXT~L~{x_u}~{y_u}~{mm_to_u(size)}~{mm_to_u(rotation)}~none~{layer}~~{mm_to_u(font_size)}~{text_str}~ ~gge{id_str}"


# ── Hatch generation (full ring, split around the TH corridor) ────

def _corridor_split(x1, x2, y):
    """Split a hatch segment [x1,x2] at row y around the TH trace corridor.
    Returns a list of (x1,x2) sub-segments that avoid the corridor rect:
    the traces run down the middle (|x| < 5mm) from the centre to y=TH_FAN_Y."""
    CORR_W = 5.0
    if y > CY + TH_FAN_Y or y < CY - 6.0:
        return [(x1, x2)]
    if x2 <= CX - CORR_W or x1 >= CX + CORR_W:
        return [(x1, x2)]
    out = []
    if x1 < CX - CORR_W:
        out.append((x1, CX - CORR_W))
    if x2 > CX + CORR_W:
        out.append((CX + CORR_W, x2))
    return out


def _clip_segs_epro(segs):
    """Apply the TH-corridor cut to vertical segments and clear circular
    cutouts (TH+/- zones + 4 M3 holes) on both orientations."""
    CORR_W = 5.0
    out = []
    for (x1, y1, x2, y2) in segs:
        cur = [(x1, y1, x2, y2)]
        # corridor rect: |x-CX| < CORR_W, y in [CY-6, CY+TH_FAN_Y]
        for (a1, b1, a2, b2) in list(cur):
            cur.remove((a1, b1, a2, b2))
            if a1 == a2:  # vertical
                if abs(a1 - CX) < CORR_W and max(b1, b2) > CY - 6.0 and min(b1, b2) < CY + TH_FAN_Y:
                    if min(b1, b2) < CY - 6.0: cur.append((a1, min(b1, b2), a1, CY - 6.0))
                    if max(b1, b2) > CY + TH_FAN_Y: cur.append((a1, CY + TH_FAN_Y, a1, max(b1, b2)))
                else:
                    cur.append((a1, b1, a1, b2))
            else:  # horizontal
                if CY - 6.0 <= b1 <= CY + TH_FAN_Y and max(a1, a2) > CX - CORR_W and min(a1, a2) < CX + CORR_W:
                    if min(a1, a2) < CX - CORR_W: cur.append((min(a1, a2), b1, CX - CORR_W, b1))
                    if max(a1, a2) > CX + CORR_W: cur.append((CX + CORR_W, b1, max(a1, a2), b1))
                else:
                    cur.append((a1, b1, a2, b1))
        # circular cutouts
        cuts = [(CX, CY + TH_ZONE_Y, 13.0)]
        for i in range(4):
            ang = math.radians(i * 90 + 45)
            cuts.append((CX + (MOUNT_BCD / 2) * math.cos(ang), CY - (MOUNT_BCD / 2) * math.sin(ang), HATCH_HOLE_CLEAR))
        for (ccx, ccy, cr) in cuts:
            nxt = []
            for (a1, b1, a2, b2) in cur:
                if a1 == a2:
                    if abs(a1 - ccx) >= cr:
                        nxt.append((a1, b1, a1, b2)); continue
                    dy = math.sqrt(cr * cr - (a1 - ccx) ** 2); lo, hi = ccy - dy, ccy + dy
                    if b2 <= lo or b1 >= hi:
                        nxt.append((a1, b1, a1, b2)); continue
                    if b1 < lo: nxt.append((a1, b1, a1, lo))
                    if b2 > hi: nxt.append((a1, hi, a1, b2))
                else:
                    if abs(b1 - ccy) >= cr:
                        nxt.append((a1, b1, a2, b1)); continue
                    dx = math.sqrt(cr * cr - (b1 - ccy) ** 2); lo, hi = ccx - dx, ccx + dx
                    if a2 <= lo or a1 >= hi:
                        nxt.append((a1, b1, a2, b1)); continue
                    if a1 < lo: nxt.append((a1, b1, lo, b1))
                    if a2 > hi: nxt.append((hi, b1, a2, b1))
            cur = nxt
        out.extend(cur)
    return out

def hatch_segments(revision):
    """Full-ring cross-hatch on F.Cu as (x1,y1,x2,y2) mm segments.
    v1: only the central ±10mm band (original bug — kept for history).
    v2/v3: full r=10..90mm ring; v3 splits around the TH corridor."""
    segs = []
    for y in [CY - OUTER_R + i * HATCH_GRID for i in range(int(2 * HATCH_OUTER_R / HATCH_GRID) + 1)]:
        dy = y - CY
        r2o = HATCH_OUTER_R**2 - dy**2
        if r2o <= 0:
            continue
        xr = math.sqrt(r2o)
        r2i = HATCH_INNER_R**2 - dy**2
        if revision == 1:
            # original behaviour: full-width line only in the central band
            if abs(dy) <= 10.0:
                segs.append((CX - xr, y, CX + xr, y))
            continue
        if r2i > 0:
            xi = math.sqrt(r2i)
            for (a, b) in _corridor_split(CX - xr, CX - xi, y):
                segs.append((a, y, b, y))
            for (a, b) in _corridor_split(CX + xi, CX + xr, y):
                segs.append((a, y, b, y))
        else:
            for (a, b) in _corridor_split(CX - xr, CX + xr, y):
                segs.append((a, y, b, y))

    for x in [CX - OUTER_R + i * HATCH_GRID for i in range(int(2 * HATCH_OUTER_R / HATCH_GRID) + 1)]:
        dx = x - CX
        r2o = HATCH_OUTER_R**2 - dx**2
        if r2o <= 0:
            continue
        yr = math.sqrt(r2o)
        r2i = HATCH_INNER_R**2 - dx**2
        if revision == 1:
            if abs(dx) <= 10.0:
                segs.append((x, CY - yr, x, CY + yr))
            continue
        if r2i > 0:
            yi = math.sqrt(r2i)
            segs.append((x, CY - yr, x, CY - yi))
            segs.append((x, CY + yi, x, CY + yr))
        else:
            segs.append((x, CY - yr, x, CY + yr))
    return _clip_segs_epro(segs)


# ── Build the PCB document ─────────────────────────────────────────

def build_pcb_json(revision):
    """Build the complete PCB JSON document."""
    shapes = []

    # Layer IDs:
    #   1 = TopLayer (F.Cu)    2 = BottomLayer (B.Cu)
    #   3 = TopSilkLayer (F.Silkscreen)   5/6 = solder masks
    #   9 = BoardOutlineLayer (Edge.Cuts)  11 = MultiLayer

    # ── Board outline (circle on Edge.Cuts = layer 9) ──
    shapes.append(circle_shape(CX, CY, BOARD_R, 0.1, 9, ""))

    # ── Bottom Copper Spiral (layer 2 = B.Cu) ──
    pts = spiral_points(INNER_R, OUTER_R, A_SPIRAL, 4000)
    seg_size = 500
    for i in range(0, len(pts), seg_size):
        seg = pts[i:i + seg_size + 1]
        if len(seg) < 2:
            continue
        shapes.append(track_shape(seg, TRACE_W, 2, "H+"))

    # ── Centre pad (H+) — circle on B.Cu ──
    shapes.append(pad_shape(CX, CY, C_PAD_R * 2, C_PAD_R * 2, 2, "H+", "1"))

    # ── Thermistor pads ──
    # v1/v2: SMD pads on B.Cu with TH/TH_GND nets
    # v3:    copper-graphic rects on F.Cu (no net) + mask/paste openings,
    #        matching the KiCad-validated no-net approach (DRC stays clean)
    th_x1 = CX - (TH_GAP + TH_SIZE / 2)
    th_x2 = CX + (TH_GAP + TH_SIZE / 2)
    if revision <= 2:
        shapes.append(pad_shape(th_x1, CY, TH_SIZE, TH_SIZE, 2, "TH", "2"))
        shapes.append(pad_shape(th_x2, CY, TH_SIZE, TH_SIZE, 2, "TH_GND", "3"))
    else:
        shapes.append(rect_shape(th_x1, CY, TH_SIZE, TH_SIZE, 1))
        shapes.append(rect_shape(th_x2, CY, TH_SIZE, TH_SIZE, 1))
        shapes.append(rect_shape(th_x1, CY, TH_SIZE + 0.4, TH_SIZE + 0.4, 5))  # mask open
        shapes.append(rect_shape(th_x2, CY, TH_SIZE + 0.4, TH_SIZE + 0.4, 5))
        shapes.append(rect_shape(th_x1, CY, TH_SIZE + 0.2, TH_SIZE + 0.2, 7))  # paste
        shapes.append(rect_shape(th_x2, CY, TH_SIZE + 0.2, TH_SIZE + 0.2, 7))

    # ── TH+/TH- traces to edge solder zones (v3) ──
    if revision >= 3:
        # run down the middle from each pad to y=TH_FAN_Y, then fan out
        for sx in (th_x1, th_x2):
            shapes.append(track_shape([(sx, CY), (sx, CY + TH_FAN_Y)], TH_TRACE_W, 1, ""))
        shapes.append(track_shape([(th_x1, CY + TH_FAN_Y), (CX - TH_ZONE_X, TH_ZONE_Y)], TH_TRACE_W, 1, ""))
        shapes.append(track_shape([(th_x2, CY + TH_FAN_Y), (CX + TH_ZONE_X, TH_ZONE_Y)], TH_TRACE_W, 1, ""))
        # edge solder zones: filled F.Cu circles + mask openings + silk labels
        for zx in (CX - TH_ZONE_X, CX + TH_ZONE_X):
            shapes.append(circle_shape(zx, CY + TH_ZONE_Y, TH_ZONE_R, 0.1, 1, ""))
            shapes.append(circle_shape(zx, CY + TH_ZONE_Y, TH_ZONE_R + 0.5, 0.1, 5, ""))
        shapes.append(text_shape(CX - TH_LABEL_X, CY + TH_LABEL_Y, "TH-", 0.3, 3))
        shapes.append(text_shape(CX + TH_LABEL_X, CY + TH_LABEL_Y, "TH+", 0.3, 3))

    # ── Outer pad (H-) at spiral end ──
    t_end = OUTER_R / A_SPIRAL
    ox = CX + OUTER_R * math.cos(t_end)
    oy = CY - OUTER_R * math.sin(t_end)
    shapes.append(pad_shape(ox, oy, CONN_PAD_R * 2, CONN_PAD_R * 2, 2, "H-", "4"))

    # ── Top Copper Balancing Hatch (layer 1 = F.Cu) ──
    for (x1, y1, x2, y2) in hatch_segments(revision):
        shapes.append(track_shape([(x1, y1), (x2, y2)], HATCH_TW, 1, ""))

    # ── Mounting holes (4× NPTH at 45/135/225/315) ──
    for i in range(4):
        ang = math.radians(i * 90 + 45)
        mx = CX + (MOUNT_BCD / 2) * math.cos(ang)
        my = CY - (MOUNT_BCD / 2) * math.sin(ang)
        shapes.append(pad_shape(mx, my, MOUNT_DRILL, MOUNT_DRILL, 11, "", str(i + 5),
                                hole_r=MOUNT_DRILL / 2, shape="ELLIPSE"))
        shapes.append(circle_shape(mx, my, MOUNT_PAD_R, 0.2, 3, ""))
        if revision >= 3:
            shapes.append(text_shape(mx, my - 4, f"H{i+1}", 0.3, 3))

    # ── Silkscreen labels ──
    if revision >= 3:
        shapes.append(text_shape(CX, CY + 14, "TH (NTC)  H+ inner / H- outer", 0.3, 3))
    else:
        shapes.append(text_shape(CX, CY + 14, "H+ / TH", 0.3, 3))
    shapes.append(text_shape(ox, oy - 6, "H-", 0.3, 3))
    shapes.append(text_shape(CX, CY + BOARD_R - 4,
                             "Core-RTheta 220mm 24V 3.86ohm 149W 2oz", 0.2, 3))

    # ── Build the head ──
    head = {
        "docType": "3",
        "editorVersion": "2.1.0",
        "c_para": {},
        "x": mm_to_u(CX - BOARD_R - 10),
        "y": mm_to_u(CY - BOARD_R - 10),
        "w": mm_to_u(BOARD_D + 20),
        "h": mm_to_u(BOARD_D + 20),
        "px": 0,
        "py": 0,
        "page": 1,
        "pageCount": 1,
        "pageCurrent": 1,
        "BBox": {
            "x": mm_to_u(CX - BOARD_R - 10),
            "y": mm_to_u(CY - BOARD_R - 10),
            "w": mm_to_u(BOARD_D + 20),
            "h": mm_to_u(BOARD_D + 20)
        }
    }

    canvas = {
        "width": 240,
        "height": 240,
        "bg": "#0D1117",
        "grid": 10,
        "unit": "mm",
        "snap": 0.5,
        "origin": "center"
    }

    # ── dataStr for PCB (layers, DRC rules, netlist) ──
    data_str = {
        "layers": [
            {"id": 1, "name": "TopLayer", "color": "#FF0000", "visible": True, "active": False},
            {"id": 2, "name": "BottomLayer", "color": "#0000FF", "visible": True, "active": True},
            {"id": 3, "name": "TopSilkLayer", "color": "#FFFFFF", "visible": True, "active": False},
            {"id": 4, "name": "BottomSilkLayer", "color": "#808080", "visible": True, "active": False},
            {"id": 5, "name": "TopSolderMaskLayer", "color": "#800080", "visible": True, "active": False},
            {"id": 6, "name": "BottomSolderMaskLayer", "color": "#800080", "visible": True, "active": False},
            {"id": 7, "name": "TopPasteLayer", "color": "#808080", "visible": True, "active": False},
            {"id": 8, "name": "BottomPasteLayer", "color": "#808080", "visible": True, "active": False},
            {"id": 9, "name": "BoardOutlineLayer", "color": "#00FF00", "visible": True, "active": False},
            {"id": 11, "name": "MultiLayer", "color": "#C0C0C0", "visible": True, "active": False},
            {"id": 21, "name": "DRCErrorLayer", "color": "#FF0000", "visible": True, "active": False},
            {"id": 22, "name": "GuideLayer", "color": "#00FF00", "visible": True, "active": False},
        ],
        "DRCRULE": {
            "default": {
                "trackWidth": mm_to_u(TRACE_W),
                "clearance": mm_to_u(TRACE_SP),
                "viaHoleDiameter": mm_to_u(1.0),
                "viaDiameter": mm_to_u(2.0),
                "holeDiameter": mm_to_u(MOUNT_DRILL),
                "outlineClearance": mm_to_u(EDGE_CLR),
                "island": False,
                "unconnect": False,
                "padConnect": 0,
                "sameNet": False,
                "copper": mm_to_u(EDGE_CLR),
            }
        },
        "netlist": [
            {"name": "H+", "pins": ["1"]},
            {"name": "H-", "pins": ["4"]},
            {"name": "TH", "pins": ["2"]},
            {"name": "TH_GND", "pins": ["3"]},
        ]
    }

    doc = {
        "head": head,
        "canvas": canvas,
        "shape": shapes,
        "BBox": head["BBox"],
        "dataStr": json.dumps(data_str) if isinstance(data_str, dict) else data_str,
    }
    return doc


# ── Schematic document ─────────────────────────────────────────────

def build_schematic_json(revision):
    """Build the schematic document (net description)."""
    shapes = []
    if revision >= 3:
        lines = [
            (100, 60, "J1 — Screw_Terminal_01x04 (4-pin, Phoenix MKDS 5.08mm)"),
            (100, 80, "  J1.1 = +24V   J1.2 = H-   J1.3 = TH   J1.4 = GND"),
            (100, 100, "F1 — Fuse 6.3A (2512) in the +24V heater supply"),
            (100, 120, "  +24V -> J1.1 -> F1.2 -> F1.1 -> H+ -> R1.1"),
            (100, 140, "R1 — Heater 3.86 ohm (PCB spiral, 149W @ 24V)"),
            (100, 160, "  R1.1 = H+   R1.2 = GND"),
            (100, 180, "TH1 — NTC Thermistor 100K B=3950 (0805, board centre)"),
            (100, 200, "  TH1.1 = TH (J1.3)   TH1.2 = GND (J1.4)"),
            (100, 230, "Power: +24V / GND rails with PWR_FLAGs (fed externally)"),
            (100, 250, "Core-RTheta 220mm Heated Bed — EasyEDA Pro"),
        ]
    else:
        lines = [
            (100, 80, "H+ (24V)"),
            (100, 100, "H- (GND)"),
            (100, 120, "TH (100K NTC)"),
            (100, 140, "TH_GND"),
            (100, 170, "Heater: 3.86ohm PCB trace"),
            (100, 190, "Thermistor: 100K B=3950 NTC"),
            (100, 210, "Core-RTheta 220mm Heated Bed"),
        ]
    for x, y, t in lines:
        shapes.append(text_shape(x, y, t, 0.3, 1))

    head = {
        "docType": "1",
        "editorVersion": "2.1.0",
        "c_para": {},
        "x": 0,
        "y": 0,
        "w": 400,
        "h": 300,
        "px": 0,
        "py": 0,
        "page": 1,
        "pageCount": 1,
        "pageCurrent": 1,
        "BBox": {"x": 0, "y": 0, "w": 400, "h": 300}
    }

    canvas = {
        "width": 400,
        "height": 300,
        "bg": "#FFFFFF",
        "grid": 10,
        "unit": "mm",
        "snap": 0.5,
        "origin": "center"
    }

    return {
        "head": head,
        "canvas": canvas,
        "shape": shapes,
        "BBox": head["BBox"],
    }


REVISIONS = {
    "1.0.0": {"revision": 1, "desc": "Initial release — spiral heater + balancing hatch (central band only), H+/H- pads, TH pads on B.Cu"},
    "2.0.0": {"revision": 2, "desc": "Full-ring balancing hatch, H1-H4 mounting holes, silkscreen labels"},
    "3.0.0": {"revision": 3, "desc": "TH+/TH- traces to edge solder zones, no-net copper thermistor pads (DRC-clean), corridor in hatch, centred board, fuse in schematic"},
}


def generate_epro(output_path, version="3.0.0"):
    """Generate the .epro project file as a ZIP."""
    assert version in REVISIONS, f"unknown version {version}"
    revision = REVISIONS[version]["revision"]
    print(f"Generating .epro v{version} (revision {revision})...")

    pcb_doc = build_pcb_json(revision)
    sch_doc = build_schematic_json(revision)

    pcb_json_str = json.dumps(pcb_doc, indent=2)
    sch_json_str = json.dumps(sch_doc, indent=2)

    print(f"  PCB document: {len(pcb_doc['shape'])} shapes, {len(pcb_json_str):,} bytes")
    print(f"  Schematic: {len(sch_doc['shape'])} shapes, {len(sch_json_str):,} bytes")

    project_name = "Core-RTheta-Heated-Bed-220mm"

    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        project_json = {
            "name": project_name,
            "version": version,
            "description": REVISIONS[version]["desc"],
            "created": int(time.time()),
            "modified": int(time.time()),
            "editorVersion": "2.1.0",
            "projectType": "pcb",
            "pages": [{"id": 1, "name": "Sheet_1"}],
            "pcb": {"id": 1, "name": "PCB_1"}
        }
        zf.writestr("project.json", json.dumps(project_json, indent=2))
        zf.writestr(f"{project_name}.json", pcb_json_str)

        sch_combined = {
            "head": sch_doc["head"],
            "canvas": sch_doc["canvas"],
            "shape": sch_doc["shape"],
            "BBox": sch_doc["BBox"],
        }
        zf.writestr(f"{project_name}-sch.json", json.dumps(sch_combined, indent=2))
        zf.writestr(f"{project_name}-sch-1.json", json.dumps(sch_doc, indent=2))

        readme = f"""Core-RTheta 220mm Heated Bed PCB - EasyEDA Pro Project

Open this .epro file directly in EasyEDA Pro.

Version: {version}
{REVISIONS[version]["desc"]}

Variant: 2oz copper
Resistance: 3.86 ohm
Power: 149W @ 24V
Fill factor: 62.5%

Layers:
  Bottom Copper (B.Cu): Heater spiral (1.0mm trace, 0.6mm spacing)
  Top Copper (F.Cu): Balancing cross-hatch{", TH+/TH- traces + edge solder zones" if revision >= 3 else ""}
  Top Silkscreen: Labels
  Board Outline: 220mm circle

Mounting: 4x M3 on 200mm BCD at 45 degrees
Thermistor: NTC 100K B=3950 at centre{", TH+/TH- routed to edge solder zones" if revision >= 3 else ""}

Generated: generate_epro.py
"""
        zf.writestr("README.txt", readme)

    file_size = os.path.getsize(output_path)
    print(f"  Written: {output_path}")
    print(f"  Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
    return output_path


def generate_all():
    """Generate the current .epro plus the version-history archive."""
    here = os.path.dirname(os.path.abspath(__file__))

    # current deliverable
    generate_epro(os.path.join(here, "Core-RTheta-Heated-Bed-220mm.epro"), "3.0.0")

    # version archive
    for version in sorted(REVISIONS):
        vdir = os.path.join(here, "versions", version)
        os.makedirs(vdir, exist_ok=True)
        generate_epro(os.path.join(vdir, "Core-RTheta-Heated-Bed-220mm.epro"), version)

    print("\nAll versions generated.")


if __name__ == "__main__":
    generate_all()
