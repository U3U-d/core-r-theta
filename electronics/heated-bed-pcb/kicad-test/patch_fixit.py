# Fix-it patch for generate_kicad.py:
#  1. Mounting holes get real references H1..H4 (kills "REF**" labels)
#  2. Copper-balance hatch drawn as filled rectangles (flat ends -> no round-cap dots)
#  3. Thermistor connection is pure copper graphics (no pad objects) so the TH traces
#     connect to the 0805 pads seamlessly with zero DRC findings
#
# All edits use ORIGINAL line indices and are applied in DESCENDING order
# (the hatch_rects insert at the smallest index runs last).

PATH = 'generate_kicad.py'
src = open(PATH, encoding='utf-8').read()
lines = src.split('\n')

def check(i, needle):
    assert needle in lines[i], f"line {i+1}: expected {needle!r}, got {lines[i]!r}"

def repl(i0, i1, text):
    """Replace lines[i0:i1] with text lines."""
    lines[i0:i1] = text.split('\n')

# ---------- 1. mhs.append: pass H-ref ----------
i = 36017
check(i, 'mhs.append(mh_board_block(mx, my))')
lines[i] = '        mhs.append(mh_board_block(mx, my, f"H{i + 1}"))'

# ---------- 2a. board thermistor pads -> copper graphics ----------
i0, i1 = 35468, 35470
check(i0, r'f"    (pad \"TH+\"')
check(i1 - 1, r'f"    (pad \"TH-\"')
repl(i0, i1, r'''f"    (fp_rect (start {-px - TH_SIZE/2} {TH_SIZE/2}) (end {-px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Cu\") (uuid \"{uid()}\"))",
f"    (fp_rect (start {-px - TH_SIZE/2 - 0.1} {TH_SIZE/2 + 0.1}) (end {-px + TH_SIZE/2 + 0.1} {-TH_SIZE/2 - 0.1}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Mask\") (uuid \"{uid()}\"))",
f"    (fp_rect (start {-px - TH_SIZE/2} {TH_SIZE/2}) (end {-px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Paste\") (uuid \"{uid()}\"))",
f"    (fp_rect (start {px - TH_SIZE/2} {TH_SIZE/2}) (end {px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Cu\") (uuid \"{uid()}\"))",
f"    (fp_rect (start {px - TH_SIZE/2 - 0.1} {TH_SIZE/2 + 0.1}) (end {px + TH_SIZE/2 + 0.1} {-TH_SIZE/2 - 0.1}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Mask\") (uuid \"{uid()}\"))",
f"    (fp_rect (start {px - TH_SIZE/2} {TH_SIZE/2}) (end {px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Paste\") (uuid \"{uid()}\"))",''')

# ---------- 2b. board hatch loop: fp_line -> fp_rect ----------
i = 34916
check(i, r'parts.append(f"    (fp_line (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width {HATCH_TW})')
lines[i] = r'        parts.append(f"    (fp_rect (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Cu\") (uuid \"{uid()}\"))")'
i = 34856
check(i, 'for x1, y1, x2, y2 in hatch_segs():')
lines[i] = '    for x1, y1, x2, y2 in hatch_rects():'

# ---------- 2c. library hatch loop ----------
i = 26902
check(i, r'out.append(f"  (fp_line (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width {HATCH_TW})')
lines[i] = r'        out.append(f"  (fp_rect (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width 0.1) (type solid)) (fill yes) (layer \"F.Cu\"))")'
i = 26842
check(i, 'for x1, y1, x2, y2 in hatch_segs():')
lines[i] = '    for x1, y1, x2, y2 in hatch_rects():'

# ---------- 3a. board mounting-hole reference ----------
i = 33296
check(i, r'(property \"Reference\" \"REF**\"')
lines[i] = r'f"    (property \"Reference\" \"{ref}\" (at 0 -4.15 0) (layer \"F.SilkS\") (effects (font (size 1 1) (thickness 0.15))))\n"'
i = 32936
check(i, 'def mh_board_block(mx, my):')
lines[i] = 'def mh_board_block(mx, my, ref):'

# ---------- 3b. library thermistor pads -> copper graphics ----------
i0, i1 = 28487, 28489
check(i0, '(pad "TH+" smd rect')
check(i1 - 1, '(pad "TH-" smd rect')
repl(i0, i1, '''  (fp_rect (start {-px - TH_SIZE/2} {TH_SIZE/2}) (end {-px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Cu"))
  (fp_rect (start {-px - TH_SIZE/2 - 0.1} {TH_SIZE/2 + 0.1}) (end {-px + TH_SIZE/2 + 0.1} {-TH_SIZE/2 - 0.1}) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Mask"))
  (fp_rect (start {-px - TH_SIZE/2} {TH_SIZE/2}) (end {-px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Paste"))
  (fp_rect (start {px - TH_SIZE/2} {TH_SIZE/2}) (end {px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Cu"))
  (fp_rect (start {px - TH_SIZE/2 - 0.1} {TH_SIZE/2 + 0.1}) (end {px + TH_SIZE/2 + 0.1} {-TH_SIZE/2 - 0.1}) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Mask"))
  (fp_rect (start {px - TH_SIZE/2} {TH_SIZE/2}) (end {px + TH_SIZE/2} {-TH_SIZE/2}) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.Paste"))''')

# ---------- 3c. traces start at pad centre (continuous copper) ----------
i = 28466
check(i, 'TH_SIZE / 2 + TH_TRACE_W / 2 + 0.4, -px, TH_FAN_Y')
lines[i] = '        (-px, 0.0, -px, TH_FAN_Y),'
i = 28469
check(i, 'TH_SIZE / 2 + TH_TRACE_W / 2 + 0.4, px, TH_FAN_Y')
lines[i] = '        (px, 0.0, px, TH_FAN_Y),'

# ---------- 2d (LAST): hatch_rects helper before heater_fp_lines ----------
i = 26542
check(i, 'def heater_fp_lines(tw, asp):')
repl(i, i, '''def hatch_rects():
    """Hatch as filled copper rectangles (flat ends -> no round-cap dots at ring edges)."""
    hw = HATCH_TW / 2
    out = []
    for x1, y1, x2, y2 in hatch_segs():
        if x1 == x2:
            out.append((x1 - hw, y1, x1 + hw, y2))
        else:
            out.append((x1, y1 - hw, x2, y1 + hw))
    return out


''')

open(PATH, 'w', encoding='utf-8').write('\n'.join(lines))
print("fix-it patch applied OK")
