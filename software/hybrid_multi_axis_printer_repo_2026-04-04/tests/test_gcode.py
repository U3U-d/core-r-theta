from hybrid_multi_axis_printer.gcode import parse_gcode_lines


def test_gcode_parser_tracks_relative_extrusion():
    lines = [
        "G90",
        "M83",
        "G0 X0 Y0 Z0.2 F3000",
        "G1 X10 Y0 E0.5 F1200",
        "G1 X10 Y10 E0.25",
        "G1 E-0.8 F1800",
    ]
    moves = parse_gcode_lines(lines)

    assert len(moves) == 4
    assert moves[1].is_printing
    assert abs(moves[1].length - 10.0) < 1e-9
    assert moves[-1].is_retraction
