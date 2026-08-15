# Applies the TH trace routing edits to generate_kicad.py.
# Operates on original line indices (bottom-up so indices stay valid),
# then writes the file back with CRLF preserved (Windows text mode).

PATH = 'generate_kicad.py'
src = open(PATH, encoding='utf-8').read()  # universal newlines -> '\n'
lines = src.split('\n')

def replace_lines(i0, i1, new_text):
    """Replace lines[i0:i1] (0-based, inclusive of i0, exclusive of i1) with new_text lines."""
    assert i0 < i1 and i1 <= len(lines), (i0, i1, len(lines))
    lines[i0:i1] = new_text.split('\n')

# ---------- 5. thermistor_board_block (original lines 36112..36772, 1-based) ----------
i0, i1 = 36111, 36772
assert 'def thermistor_board_block' in lines[i0], lines[i0]
assert lines[i1 - 1].strip() == 'f"  )")', lines[i1 - 1]
NEW_TBB = '''def thermistor_board_block():
    px = TH_GAP + TH_SIZE / 2
    zr = H_PAD_D / 2
    mz = zr + H_MASK_OVR
    parts = [f"  (footprint \\"HeatedBed:HeatedBed_Thermistor\\" (layer \\"F.Cu\\") (uuid \\"{uid()}\\")",
             f"    (at 0 0 0)",
             f"    (descr \\"0805 NTC thermistor at board centre; TH+/TH- traces to edge solder zones (F.Cu, no nets)\\")",
             f"    (tags \\"thermistor NTC heated-bed sensor\\")",
             f"    (attr board_only)",
             f"    (fp_text reference \\"TH1\\" (at 0 -3 0) (layer \\"F.SilkS\\") (effects (font (size 1 1) (thickness 0.15))) (uuid \\"{uid()}\\"))",
             f"    (fp_text value \\"100K B=3950\\" (at 0 3 0) (layer \\"F.Fab\\") (effects (font (size 1 1) (thickness 0.15))) (uuid \\"{uid()}\\"))",
             f"    (fp_circle (center 0 0) (end 4 0) (stroke (width 0.05) (type solid)) (fill no) (layer \\"F.CrtYd\\") (uuid \\"{uid()}\\"))",
             f"    (pad \\"TH+\\" smd rect (at {-px} 0) (size {TH_SIZE} {TH_SIZE}) (layers \\"F.Cu\\" \\"F.Paste\\" \\"F.Mask\\") (uuid \\"{uid()}\\"))",
             f"    (pad \\"TH-\\" smd rect (at {px} 0) (size {TH_SIZE} {TH_SIZE}) (layers \\"F.Cu\\" \\"F.Paste\\" \\"F.Mask\\") (uuid \\"{uid()}\\"))"]
    for x1, y1, x2, y2 in th_trace_segs():
        parts.append(f"    (fp_line (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width {TH_TRACE_W}) (type solid)) (layer \\"F.Cu\\") (uuid \\"{uid()}\\"))")
    for cx, lab in [(-TH_ZONE_X, "TH+"), (TH_ZONE_X, "TH-")]:
        parts.append(f"    (fp_circle (center {cx} {TH_ZONE_Y}) (end {cx + zr} {TH_ZONE_Y}) (stroke (width 0.15) (type solid)) (fill yes) (layer \\"F.Cu\\") (uuid \\"{uid()}\\"))")
        parts.append(f"    (fp_circle (center {cx} {TH_ZONE_Y}) (end {cx + mz} {TH_ZONE_Y}) (stroke (width 0.15) (type solid)) (fill yes) (layer \\"F.Mask\\") (uuid \\"{uid()}\\"))")
        parts.append(f"    (fp_text user \\"{lab}\\" (at {cx} {TH_ZONE_Y + 6} 0) (layer \\"F.SilkS\\") (effects (font (size 1 1) (thickness 0.15))) (uuid \\"{uid()}\\"))")
    parts.append("  )")
    return "\\n".join(parts)'''
replace_lines(i0, i1, NEW_TBB)

# ---------- 4. build_mod_thermistor (original lines 28432..29152) ----------
i0, i1 = 28431, 29152
assert 'def build_mod_thermistor' in lines[i0], lines[i0]
assert lines[i1 - 1].strip() == '"""', lines[i1 - 1]
NEW_BMT = '''def th_trace_segs():
    """TH+/TH- trace segments (3 per side) from the centre 0805 pads to the edge zones."""
    px = TH_GAP + TH_SIZE / 2
    return [
        (-px, TH_SIZE / 2, -px, TH_FAN_Y),
        (-px, TH_FAN_Y, -TH_ZONE_X, TH_FAN_Y),
        (-TH_ZONE_X, TH_FAN_Y, -TH_ZONE_X, TH_ZONE_Y),
        (px, TH_SIZE / 2, px, TH_FAN_Y),
        (px, TH_FAN_Y, TH_ZONE_X, TH_FAN_Y),
        (TH_ZONE_X, TH_FAN_Y, TH_ZONE_X, TH_ZONE_Y),
    ]


def build_mod_thermistor():
    px = TH_GAP + TH_SIZE / 2
    zr = H_PAD_D / 2
    mz = zr + H_MASK_OVR
    out = [f"""(footprint "HeatedBed_Thermistor" (version 20260206) (generator "freebuff")
  (layer "F.Cu")
  (descr "0805 NTC thermistor at board centre; TH+/TH- traces to edge solder zones (F.Cu, no nets)")
  (tags "thermistor NTC heated-bed sensor")
  (attr board_only)
  (fp_text reference "TH1" (at 0 -3 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "100K B=3950" (at 0 3 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_circle (center 0 0) (end 4 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
  (pad "TH+" smd rect (at {-px} 0) (size {TH_SIZE} {TH_SIZE}) (layers "F.Cu" "F.Paste" "F.Mask"))
  (pad "TH-" smd rect (at {px} 0) (size {TH_SIZE} {TH_SIZE}) (layers "F.Cu" "F.Paste" "F.Mask"))"""]
    for x1, y1, x2, y2 in th_trace_segs():
        out.append(f"  (fp_line (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (stroke (width {TH_TRACE_W}) (type solid)) (layer \\"F.Cu\\"))")
    for cx, lab in [(-TH_ZONE_X, "TH+"), (TH_ZONE_X, "TH-")]:
        out.append(f"  (fp_circle (center {cx} {TH_ZONE_Y}) (end {cx + zr} {TH_ZONE_Y}) (stroke (width 0.15) (type solid)) (fill yes) (layer \\"F.Cu\\"))")
        out.append(f"  (fp_circle (center {cx} {TH_ZONE_Y}) (end {cx + mz} {TH_ZONE_Y}) (stroke (width 0.15) (type solid)) (fill yes) (layer \\"F.Mask\\"))")
        out.append(f"  (fp_text user \\"{lab}\\" (at {cx} {TH_ZONE_Y + 6} 0) (layer \\"F.SilkS\\") (effects (font (size 1 1) (thickness 0.15))))")
    out.append(")")
    return "\\n".join(out)'''
replace_lines(i0, i1, NEW_BMT)

# ---------- 3. hatch_segs return filter (line 6081) ----------
i0, i1 = 6080, 6081
assert lines[i0].strip() == 'return segs', lines[i0]
lines[i0] = '    return [s for s in segs if not _in_th_corridor(*s)]'

# ---------- 2. corridor helper before hatch_segs (line 4341) ----------
i0 = 4340
assert 'def hatch_segs():' in lines[i0], lines[i0]
HELPER = '''def _in_th_corridor(x1, y1, x2, y2):
    """True if an axis-aligned hatch segment intersects the TH trace corridor (cosmetic cut)."""
    if x1 == x2:  # vertical segment at x=x1
        return (-CORRIDOR_HW <= x1 <= CORRIDOR_HW
                and max(y1, y2) >= CORRIDOR_Y0 and min(y1, y2) <= CORRIDOR_Y1)
    # horizontal segment at y=y1
    return (CORRIDOR_Y0 <= y1 <= CORRIDOR_Y1
            and max(x1, x2) >= -CORRIDOR_HW and min(x1, x2) <= CORRIDOR_HW)'''
lines[i0:i0] = HELPER.split('\n') + ['']

# ---------- 1. constants after 'CX = 0.0; CY = 0.0' (line 2961) ----------
i0 = 2960
assert 'CX = 0.0; CY = 0.0' in lines[i0], lines[i0]
CONSTS = '''# TH trace routing: 0805 NTC at centre -> edge solder zones on F.Cu (no-net copper)
TH_TRACE_W = 1.0            # TH+/TH- trace width on F.Cu
TH_FAN_Y = 92.0             # y where the traces fan out (beyond the hatch ring r=90)
TH_ZONE_X = 8.0             # edge solder-zone centre x offset
TH_ZONE_Y = 100.0           # edge solder-zone centre y
CORRIDOR_HW = TH_GAP + TH_SIZE / 2 + TH_TRACE_W / 2 + 0.6   # hatch cut half-width (cosmetic)
CORRIDOR_Y0 = 0.0
CORRIDOR_Y1 = TH_FAN_Y'''
lines[i0] = lines[i0] + '\n' + CONSTS

# write back (Windows text mode: '\n' -> '\r\n')
with open(PATH, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print("edits applied OK; total lines:", len(lines))
