# Replace the corridor remove-filter with a split filter so the hatch ring survives.
import re

PATH = 'generate_kicad.py'
src = open(PATH, encoding='utf-8').read()

OLD_FN = '''def _in_th_corridor(x1, y1, x2, y2):
    """True if an axis-aligned hatch segment intersects the TH trace corridor (cosmetic cut)."""
    if x1 == x2:  # vertical segment at x=x1
        return (-CORRIDOR_HW <= x1 <= CORRIDOR_HW
                and max(y1, y2) >= CORRIDOR_Y0 and min(y1, y2) <= CORRIDOR_Y1)
    # horizontal segment at y=y1
    return (CORRIDOR_Y0 <= y1 <= CORRIDOR_Y1
            and max(x1, x2) >= -CORRIDOR_HW and min(x1, x2) <= CORRIDOR_HW)'''

NEW_FN = '''def _clip_corridor(x1, y1, x2, y2):
    """Split an axis-aligned hatch segment around the TH trace corridor (cosmetic cut)."""
    hw = CORRIDOR_HW
    if x1 == x2:  # vertical segment at x=x1
        if -hw <= x1 <= hw and max(y1, y2) > CORRIDOR_Y0 and min(y1, y2) < CORRIDOR_Y1:
            out = []
            if min(y1, y2) < CORRIDOR_Y0:
                out.append((x1, min(y1, y2), x1, CORRIDOR_Y0))
            if max(y1, y2) > CORRIDOR_Y1:
                out.append((x1, CORRIDOR_Y1, x1, max(y1, y2)))
            return out
        return [(x1, y1, x1, y2)]
    # horizontal segment at y=y1
    if CORRIDOR_Y0 <= y1 <= CORRIDOR_Y1 and max(x1, x2) > -hw and min(x1, x2) < hw:
        out = []
        if min(x1, x2) < -hw:
            out.append((min(x1, x2), y1, -hw, y1))
        if max(x1, x2) > hw:
            out.append((hw, y1, max(x1, x2), y1))
        return out
    return [(x1, y1, x2, y2)]'''

assert src.count(OLD_FN) == 1, "old fn not found"
src = src.replace(OLD_FN, NEW_FN)

OLD_RET = "    return [s for s in segs if not _in_th_corridor(*s)]"
NEW_RET = "    return [p for s in segs for p in _clip_corridor(*s)]"
assert src.count(OLD_RET) == 1, "old return not found"
src = src.replace(OLD_RET, NEW_RET)

open(PATH, 'w', encoding='utf-8').write(src)
print("corridor split filter applied")
