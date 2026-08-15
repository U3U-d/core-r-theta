# Center the board on an A3 sheet and the schematic content on A4.
# build_pcb lines have PLAIN quotes; sch_* lines have backslash-quotes (raw strings used).
import re

PATH = 'generate_kicad.py'
src = open(PATH, encoding='utf-8').read()
lines = src.split('\n')

def rep(i, old, new):
    assert old in lines[i], f"line {i+1}: expected {old!r}, got {lines[i]!r}"
    lines[i] = lines[i].replace(old, new)

# ---- PCB: board-level offset to A3 centre (210, 148.5) ----
rep(35918, 'mx = CX + (MOUNT_BCD / 2) * math.cos(a)', 'mx = BOARD_OX + (MOUNT_BCD / 2) * math.cos(a)')
rep(35978, 'my = CY - (MOUNT_BCD / 2) * math.sin(a)', 'my = BOARD_OY - (MOUNT_BCD / 2) * math.sin(a)')
rep(36218, '(paper "A4")', '(paper "A3")')
rep(37478, '(aux_axis_origin 0 0)', '(aux_axis_origin {BOARD_OX} {BOARD_OY})')
rep(37538, '(grid_origin 0 0)', '(grid_origin {BOARD_OX} {BOARD_OY})')
rep(38798, '(center {CX} {CY}) (end {CX + BOARD_R} {CY}) (stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts")',
            '(center {BOARD_OX} {BOARD_OY}) (end {BOARD_OX + BOARD_R} {BOARD_OY}) (stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts")')
rep(38858, '(center {CX} {CY}) (end {CX + BOARD_R - EDGE_CLR} {CY}) (stroke (width 0.05) (type dash)) (fill none) (layer "Dwgs.User")',
            '(center {BOARD_OX} {BOARD_OY}) (end {BOARD_OX + BOARD_R - EDGE_CLR} {BOARD_OY}) (stroke (width 0.05) (type dash)) (fill none) (layer "Dwgs.User")')
rep(38918, '(gr_text "TH (NTC)  H+ inner / H- outer" (at {CX} {CY + 14})',
            '(gr_text "TH (NTC)  H+ inner / H- outer" (at {BOARD_OX} {BOARD_OY + 14})')
rep(38978, '(gr_text "Core-RTheta 220mm 24V 3.86ohm 149W {vlabel}" (at {CX} {CY + BOARD_R - 4})',
            '(gr_text "Core-RTheta 220mm 24V 3.86ohm 149W {vlabel}" (at {BOARD_OX} {BOARD_OY + BOARD_R - 4})')
# heater + thermistor footprints placed at the board centre (content stays relative to origin)
rep(34273, 'f"    (at 0 0 0)",', 'f"    (at {BOARD_OX} {BOARD_OY} 0)",')
rep(35478, 'f"    (at 0 0 0)",', 'f"    (at {BOARD_OX} {BOARD_OY} 0)",')

# ---- Schematic: shift content to the A4 sheet centre (grid-aligned) ----
rep(39583, r'f"  (symbol (lib_id \"{lib}\") (at {at_x} {at_y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)"',
            r'f"  (symbol (lib_id \"{lib}\") (at {at_x + SCH_X} {at_y + SCH_Y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)"')
rep(39585, r'f"    (property \"Reference\" \"{ref}\" (id 0) (at {rx} {ry} 0){hide} (effects (font (size 1.27 1.27))))"',
            r'f"    (property \"Reference\" \"{ref}\" (id 0) (at {rx + SCH_X} {ry + SCH_Y} 0){hide} (effects (font (size 1.27 1.27))))"')
rep(39586, r'f"    (property \"Value\" \"{value}\" (id 1) (at {at_x} {value_at} 0) (effects (font (size 1.27 1.27))))"',
            r'f"    (property \"Value\" \"{value}\" (id 1) (at {at_x + SCH_X} {value_at + SCH_Y} 0) (effects (font (size 1.27 1.27))))"')
rep(39587, r'f"    (property \"Footprint\" \"{fp}\" (id 2) (at {at_x} {at_y - 5.08} 0) (effects (font (size 1.27 1.27)) hide))"',
            r'f"    (property \"Footprint\" \"{fp}\" (id 2) (at {at_x + SCH_X} {at_y - 5.08 + SCH_Y} 0) (effects (font (size 1.27 1.27)) hide))"')
rep(39588, r'f"    (property \"Datasheet\" \"\" (id 3) (at {at_x} {at_y} 0) (effects (font (size 1.27 1.27)) hide))"',
            r'f"    (property \"Datasheet\" \"\" (id 3) (at {at_x + SCH_X} {at_y + SCH_Y} 0) (effects (font (size 1.27 1.27)) hide))"')
rep(39600, r'f"  (symbol (lib_id \"{lib}\") (at {at_x} {at_y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)"',
            r'f"  (symbol (lib_id \"{lib}\") (at {at_x + SCH_X} {at_y + SCH_Y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)"')
rep(39602, r'f"    (property \"Reference\" \"{ref_name}\" (id 0) (at {at_x:.2f} {at_y + 6.35:.2f} 0) (hide yes) (effects (font (size 1.27 1.27))))"',
            r'f"    (property \"Reference\" \"{ref_name}\" (id 0) (at {at_x + SCH_X:.2f} {at_y + 6.35 + SCH_Y:.2f} 0) (hide yes) (effects (font (size 1.27 1.27))))"')
rep(39603, r'f"    (property \"Value\" \"{value}\" (id 1) (at {at_x:.2f} {value_at:.2f} 0) (effects (font (size 1.27 1.27))))"',
            r'f"    (property \"Value\" \"{value}\" (id 1) (at {at_x + SCH_X:.2f} {value_at + SCH_Y:.2f} 0) (effects (font (size 1.27 1.27))))"')
rep(39604, r'f"    (property \"Footprint\" \"\" (id 2) (at {at_x:.2f} {at_y:.2f} 0) (effects (font (size 1.27 1.27)) hide))"',
            r'f"    (property \"Footprint\" \"\" (id 2) (at {at_x + SCH_X:.2f} {at_y + SCH_Y:.2f} 0) (effects (font (size 1.27 1.27)) hide))"')
rep(39605, r'f"    (property \"Datasheet\" \"\" (id 3) (at {at_x:.2f} {at_y:.2f} 0) (effects (font (size 1.27 1.27)) hide))"',
            r'f"    (property \"Datasheet\" \"\" (id 3) (at {at_x + SCH_X:.2f} {at_y + SCH_Y:.2f} 0) (effects (font (size 1.27 1.27)) hide))"')
rep(39650, r'out.append(f"  (wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) (stroke (width 0) (type default)) (uuid \"{uid()}\"))")',
            r'out.append(f"  (wire (pts (xy {x1 + SCH_X:.2f} {y1 + SCH_Y:.2f}) (xy {x2 + SCH_X:.2f} {y2 + SCH_Y:.2f})) (stroke (width 0) (type default)) (uuid \"{uid()}\"))")')
rep(39652, r'out.append(f"  (label \"{name}\" (at {lx:.2f} {ly:.2f} 0) (effects (font (size 1.27 1.27))) (uuid \"{uid()}\"))")',
            r'out.append(f"  (label \"{name}\" (at {lx + SCH_X:.2f} {ly + SCH_Y:.2f} 0) (effects (font (size 1.27 1.27))) (uuid \"{uid()}\"))")')

# ---- constants (LAST: insert shifts later indices) ----
i = None
for j, l in enumerate(lines):
    if l.strip() == 'CX = 0.0; CY = 0.0':
        i = j
        break
assert i is not None
lines[i] = lines[i] + '\n' + '''# Sheet centering: board assembled at the A3 landscape (420x297) centre; schematic shifted to the A4 centre
BOARD_OX = 210.0            # A3 sheet centre x
BOARD_OY = 148.5            # A3 sheet centre y
SCH_X = 49.53               # schematic content shift x (39 x 1.27mm, keeps the 1.27 grid)
SCH_Y = 53.34               # schematic content shift y (42 x 1.27mm)'''

open(PATH, 'w', encoding='utf-8').write('\n'.join(lines))
print("centering patch applied OK")
