#!/usr/bin/env python3
"""
Generate SVG for 220mm circular heated bed PCB — Core-RΘ printer.

Outputs:
  - heater-spiral.svg    : The main heater trace as an Archimedean spiral
  - pcb-outline.svg      : Board outline with mounting holes
  - pcb-combined.svg     : All layers combined for EasyEDA import reference
  - pcb-copper.svg       : Copper layer only (for EasyEDA import)
  - pcb-silkscreen.svg   : Silkscreen layer

All units in mm. SVG uses 1mm = 3.779527559 px (standard 96 DPI).
For EasyEDA import: set import scale so 1mm in SVG = 1mm in PCB.
"""

import math
import os

OUTPUT_DIR = "svg-exports"

# ── Design Parameters ──────────────────────────────────────────────

BOARD_DIAMETER     = 220.0    # mm
BOARD_RADIUS       = BOARD_DIAMETER / 2.0
BOARD_THICKNESS    = 1.6      # mm

# Heater trace
TRACE_WIDTH        = 1.0      # mm
TRACE_SPACING      = 2.2      # mm (edge-to-edge gap)
PITCH              = TRACE_WIDTH + TRACE_SPACING  # 3.2 mm centre-to-centre
A_SPIRAL           = PITCH / (2.0 * math.pi)      # Archimedean parameter

# Heated zone
INNER_R            = 10.0     # mm (start radius, clear of centre)
OUTER_R            = 90.0     # mm (end radius)

# Mounting holes (4x M3 on 200mm BCD)
MOUNT_BCD          = 200.0    # mm
MOUNT_HOLE_DRILL    = 3.2      # mm
MOUNT_HOLE_PAD      = 6.0      # mm (outer pad diameter)

# Centre pad zone
CENTRE_PAD_INNER   = 3.0      # mm (solid copper pad for thermistor)
CENTRE_PAD_OUTER   = 8.0      # mm

# Board edge clearance
EDGE_CLEARANCE     = 2.0      # mm

# Pixels per mm (96 DPI = 3.7795 px/mm)
PX_PER_MM          = 3.779527559

# SVG canvas (with margin)
CANVAS_MARGIN      = 10.0     # mm
CANVAS_SIZE         = BOARD_DIAMETER + 2 * CANVAS_MARGIN


def mm_to_px(mm_val):
    return mm_val * PX_PER_MM


def svg_header(canvas_mm, viewbox_mm, name="PCB"):
    """Generate SVG opening tags."""
    w = mm_to_px(canvas_mm)
    h = mm_to_px(canvas_mm)
    vb = f"0 0 {canvas_mm} {canvas_mm}"
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{w:.2f}px" height="{h:.2f}px"
     viewBox="{vb}"
     id="{name}">
  <title>{name}</title>'''


def svg_footer():
    return '</svg>\n'


def circle(cx, cy, r, **attrs):
    """Generate SVG circle element."""
    attr_str = ' '.join(f'{k}="{v}"' for k, v in attrs.items())
    return f'  <circle cx="{cx}" cy="{cy}" r="{r}" {attr_str}/>'


def path(d, **attrs):
    """Generate SVG path element."""
    attr_str = ' '.join(f'{k}="{v}"' for k, v in attrs.items())
    return f'  <path d="{d}" {attr_str}/>'


def group(elements, **attrs):
    """Wrap elements in a group."""
    attr_str = ' '.join(f'{k}="{v}"' for k, v in attrs.items())
    lines = [f'  <g {attr_str}>']
    for el in elements:
        lines.append(f'    {el}')
    lines.append('  </g>')
    return '\n'.join(lines)


def spiral_path(cx, cy, r_start, r_end, a, num_points=2000):
    """
    Generate SVG path data for an Archimedean spiral.
    
    r(θ) = a * θ  →  θ = r / a
    
    We go from r_start to r_end, computing (x,y) = (cx + r·cos(θ), cy - r·sin(θ)).
    Note: SVG Y-axis is flipped, so -sin for standard math→SVG mapping.
    """
    theta_start = r_start / a
    theta_end = r_end / a
    
    points = []
    for i in range(num_points):
        frac = i / (num_points - 1)
        theta = theta_start + frac * (theta_end - theta_start)
        r = a * theta
        x = cx + r * math.cos(theta)
        y = cy - r * math.sin(theta)  # SVG Y-axis flipped
        points.append(f"{x:.4f},{y:.4f}")
    
    return "M " + " L ".join(points)


def mounting_holes_svg(cx, cy, bcd):
    """Generate 4 mounting holes at 0°, 90°, 180°, 270°."""
    holes = []
    for i in range(4):
        angle = math.radians(i * 90 - 90)  # Start at top (90° offset for SVG)
        x = cx + (bcd / 2.0) * math.cos(angle)
        y = cy + (bcd / 2.0) * math.sin(angle)  # SVG Y is down
        # Drill hole
        holes.append(circle(x, y, MOUNT_HOLE_DRILL / 2.0,
                           fill="white", stroke="black", **{"stroke-width": "0.1"}))
        # Keepout ring around hole
        holes.append(circle(x, y, MOUNT_HOLE_PAD / 2.0,
                           fill="none", stroke="gray", **{"stroke-width": "0.2", "stroke-dasharray": "1 1"}))
    return holes


def generate_all_svgs():
    """Generate all SVG exports."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    cx = CANVAS_SIZE / 2.0
    cy = CANVAS_SIZE / 2.0
    
    # ── 1. Main spiral (copper layer) ──
    
    spiral_d = spiral_path(cx, cy, INNER_R, OUTER_R, A_SPIRAL)
    
    # Outer ring: a circular pad at the outer end for H- connection
    outer_pad_r = OUTER_R
    outer_theta = OUTER_R / A_SPIRAL
    outer_x = cx + outer_pad_r * math.cos(outer_theta)
    outer_y = cy - outer_pad_r * math.sin(outer_theta)
    
    # Inner pad: solid circular pad at centre for H+ connection
    inner_pad_r = CENTRE_PAD_OUTER
    
    copper_elements = [
        # Board outline (reference)
        circle(cx, cy, BOARD_RADIUS,
               fill="none", stroke="#00FF00", **{"stroke-width": "0.15"}),
        # Edge clearance ring
        circle(cx, cy, BOARD_RADIUS - EDGE_CLEARANCE,
               fill="none", stroke="#00FF00", **{"stroke-width": "0.1", "stroke-dasharray": "2 2"}),
        # Heater spiral trace
        path(spiral_d, fill="none", stroke="#FF0000", **{"stroke-width": str(TRACE_WIDTH),
             "stroke-linecap": "round", "stroke-linejoin": "round"}),
        # Inner pad (H+) — copper fill
        circle(cx, cy, CENTRE_PAD_OUTER,
               fill="#FF0000", fill_opacity="0.5", stroke="#FF0000", **{"stroke-width": "0.1"}),
        # Inner thermistor pad (isolated inside inner pad)
        circle(cx, cy, 1.5,
               fill="white", stroke="#FF0000", **{"stroke-width": "0.3"}),
        # Outer pad (H-)
        circle(outer_x, outer_y, 3.0,
               fill="#FF0000", fill_opacity="0.5", stroke="#FF0000", **{"stroke-width": "0.1"}),
    ]
    
    svg_copper = (
        svg_header(CANVAS_SIZE, CANVAS_SIZE, "Heated Bed - Copper Layer")
        + '\n'
        + '\n'.join(copper_elements)
        + '\n'
        + svg_footer()
    )
    
    with open(os.path.join(OUTPUT_DIR, "pcb-copper.svg"), "w", encoding="utf-8") as f:
        f.write(svg_copper)
    print(f"Wrote pcb-copper.svg")
    
    # ── 2. Board outline + mounting holes ──
    
    outline_elements = [
        # Board edge
        circle(cx, cy, BOARD_RADIUS,
               fill="none", stroke="#00FF00", **{"stroke-width": "0.3"}),
        # Centre crosshair
        path(f"M {cx-5},{cy} L {cx+5},{cy}", stroke="#00FF00", **{"stroke-width": "0.1"}),
        path(f"M {cx},{cy-5} L {cx},{cy+5}", stroke="#00FF00", **{"stroke-width": "0.1"}),
    ] + mounting_holes_svg(cx, cy, MOUNT_BCD)
    
    svg_outline = (
        svg_header(CANVAS_SIZE, CANVAS_SIZE, "Heated Bed - Board Outline")
        + '\n'
        + '\n'.join(outline_elements)
        + '\n'
        + svg_footer()
    )
    
    with open(os.path.join(OUTPUT_DIR, "pcb-outline.svg"), "w", encoding="utf-8") as f:
        f.write(svg_outline)
    print(f"Wrote pcb-outline.svg")
    
    # ── 3. Combined (all layers) ──
    
    combined_elements = copper_elements + outline_elements
    
    svg_combined = (
        svg_header(CANVAS_SIZE, CANVAS_SIZE, "Heated Bed - Combined")
        + '\n'
        + '\n'.join(combined_elements)
        + '\n'
        + svg_footer()
    )
    
    with open(os.path.join(OUTPUT_DIR, "pcb-combined.svg"), "w", encoding="utf-8") as f:
        f.write(svg_combined)
    print(f"Wrote pcb-combined.svg")
    
    # ── 4. Silkscreen layer ──
    
    silkscreen_elements = [
        # Polarity markers
        # H+ label near centre
        f'  <text x="{cx}" y="{cy + 12}" font-family="monospace" font-size="3" fill="white" text-anchor="middle">H+</text>',
        # H- label near outer pad
        f'  <text x="{outer_x}" y="{outer_y - 5}" font-family="monospace" font-size="3" fill="white" text-anchor="middle">H-</text>',
        # Thermistor label
        f'  <text x="{cx}" y="{cy - 12}" font-family="monospace" font-size="2.5" fill="white" text-anchor="middle">TH (100K NTC)</text>',
        # Board info
        f'  <text x="{cx}" y="{cy + BOARD_RADIUS - 5}" font-family="monospace" font-size="2" fill="white" text-anchor="middle">Core-R-Theta Heated Bed | 220mm | 24V/150W | v1.0</text>',
    ]
    
    svg_silkscreen = (
        svg_header(CANVAS_SIZE, CANVAS_SIZE, "Heated Bed - Silkscreen")
        + '\n'
        + '\n'.join(silkscreen_elements)
        + '\n'
        + svg_footer()
    )
    
    with open(os.path.join(OUTPUT_DIR, "pcb-silkscreen.svg"), "w", encoding="utf-8") as f:
        f.write(svg_silkscreen)
    print(f"Wrote pcb-silkscreen.svg")
    
    # ── 5. Compute trace characteristics ──
    
    theta_start = INNER_R / A_SPIRAL
    theta_end = OUTER_R / A_SPIRAL
    num_turns = (theta_end - theta_start) / (2 * math.pi)
    trace_length = (OUTER_R**2 - INNER_R**2) / (2 * A_SPIRAL)
    
    # Resistance
    RHO_COPPER = 1.72e-2  # ohm·mm²/m
    T_COPPER = 0.035       # mm (1 oz)
    resistance = (RHO_COPPER * (trace_length / 1000.0)) / (TRACE_WIDTH * T_COPPER)
    
    print(f"\n--- Trace Summary ---")
    print(f"Trace width:          {TRACE_WIDTH} mm")
    print(f"Trace spacing:        {TRACE_SPACING} mm")
    print(f"Pitch:                {PITCH:.3f} mm")
    print(f"Inner radius:         {INNER_R} mm")
    print(f"Outer radius:         {OUTER_R} mm")
    print(f"Number of turns:      {num_turns:.1f}")
    print(f"Trace length:         {trace_length:.0f} mm ({trace_length/1000:.2f} m)")
    print(f"Resistance (20C):    {resistance:.2f} ohm")
    print(f"Current at 24V:       {24/resistance:.2f} A")
    print(f"Power at 24V:         {24**2/resistance:.0f} W")
    print(f"Current density:      {24/resistance/TRACE_WIDTH/T_COPPER:.1f} A/mm²")

    return {
        "trace_length_mm": trace_length,
        "resistance_ohms": resistance,
        "num_turns": num_turns,
        "power_watts": 24**2/resistance,
    }


if __name__ == "__main__":
    generate_all_svgs()
