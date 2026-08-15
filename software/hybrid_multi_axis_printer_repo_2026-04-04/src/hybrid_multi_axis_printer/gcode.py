from __future__ import annotations

from pathlib import Path

import numpy as np

from .types import LinearMove, MultiAxisMove


def parse_gcode_file(path: str | Path) -> list[LinearMove]:
    return parse_gcode_lines(Path(path).read_text(encoding="utf-8").splitlines())


def parse_gcode_lines(lines: list[str]) -> list[LinearMove]:
    moves: list[LinearMove] = []
    absolute_axes = True
    relative_extrusion = True
    current = {"X": 0.0, "Y": 0.0, "Z": 0.0}
    current_feed = 1800.0
    absolute_e = 0.0

    for raw_line in lines:
        line = raw_line.split(";", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        command = parts[0].upper()
        params: dict[str, float] = {}
        for token in parts[1:]:
            key = token[0].upper()
            try:
                params[key] = float(token[1:])
            except ValueError:
                continue

        if command == "G90":
            absolute_axes = True
            continue
        if command == "G91":
            absolute_axes = False
            continue
        if command == "M82":
            relative_extrusion = False
            continue
        if command == "M83":
            relative_extrusion = True
            continue
        if command == "G92":
            for axis in ("X", "Y", "Z"):
                if axis in params:
                    current[axis] = params[axis]
            if "E" in params:
                absolute_e = params["E"]
            continue
        if command not in {"G0", "G00", "G1", "G01"}:
            continue

        start = np.array([current["X"], current["Y"], current["Z"]], dtype=np.float64)
        end = start.copy()
        for axis in ("X", "Y", "Z"):
            if axis not in params:
                continue
            value = params[axis] if absolute_axes else current[axis] + params[axis]
            end["XYZ".index(axis)] = value
            current[axis] = value
        if "F" in params:
            current_feed = params["F"]

        extrusion: float | None = None
        if "E" in params:
            if relative_extrusion:
                extrusion = params["E"]
            else:
                extrusion = params["E"] - absolute_e
                absolute_e = params["E"]

        moves.append(
            LinearMove(
                command="G0" if command in {"G0", "G00"} else "G1",
                start=start,
                end=end,
                extrusion=extrusion,
                feed_mm_min=float(current_feed),
                raw_line=raw_line,
            )
        )
    return moves


def write_multi_axis_gcode(
    path: str | Path,
    moves: list[MultiAxisMove],
    nozzle_temp_c: int = 215,
    bed_temp_c: int = 60,
) -> None:
    path = Path(path)
    with path.open("w", encoding="utf-8") as handle:
        handle.write("; Hybrid multi-axis output\n")
        handle.write("G90\n")
        handle.write("M83\n")
        handle.write(f"M104 S{nozzle_temp_c}\n")
        handle.write(f"M140 S{bed_temp_c}\n")
        handle.write("G92 E0\n")
        previous_signature = None
        for move in moves:
            x = move.x
            y = move.y
            z = max(0.0, 0.0 if abs(move.z) < 1e-6 else move.z)
            command = "G1" if move.command.upper().startswith("G1") or (move.e is not None and move.e > 0.0) else "G0"
            signature = (command, round(x, 6), round(y, 6), round(z, 6), round(move.a, 6), round(move.b, 6), move.e)
            if move.e is None and signature == previous_signature:
                continue
            line = (
                f"{command} X{x:.5f} Y{y:.5f} Z{z:.5f} "
                f"A{np.degrees(move.a):.5f} B{np.degrees(move.b):.5f}"
            )
            if move.e is not None:
                line += f" E{move.e:.5f}"
            line += f" F{move.feed_mm_min:.2f}"
            if move.clearance_mm is not None:
                line += f" ; clearance={move.clearance_mm:.3f}mm"
            handle.write(line + "\n")
            previous_signature = signature
