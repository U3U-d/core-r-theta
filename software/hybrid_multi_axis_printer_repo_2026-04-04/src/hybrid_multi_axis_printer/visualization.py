from __future__ import annotations

from html import escape
from pathlib import Path

import numpy as np

from .deformation import DeformationField
from .types import LinearMove, MultiAxisMove, PrintabilityField, VolumeMesh


def _require_plotly():
    try:
        import plotly.graph_objects as go
        import plotly.io as pio
        from plotly.subplots import make_subplots
    except Exception as exc:
        raise RuntimeError("Plotly is required for pipeline visualization.") from exc
    return go, pio, make_subplots


def _sample_indices(count: int, max_count: int) -> np.ndarray:
    if count <= max_count:
        return np.arange(count, dtype=np.int64)
    return np.linspace(0, count - 1, max_count, dtype=np.int64)


def _mesh_trace(go, mesh, name: str, color: str, opacity: float, showlegend: bool = True):
    return go.Mesh3d(
        x=mesh.vertices[:, 0],
        y=mesh.vertices[:, 1],
        z=mesh.vertices[:, 2],
        i=mesh.faces[:, 0],
        j=mesh.faces[:, 1],
        k=mesh.faces[:, 2],
        color=color,
        opacity=opacity,
        name=name,
        showlegend=showlegend,
        hoverinfo="skip",
    )


def _bed_plane_trace(go, mesh, name: str = "Bed"):
    bounds = mesh.bounds
    padding = 0.15 * max(np.ptp(bounds[:, 0]), np.ptp(bounds[:, 1]), 1.0)
    x0, x1 = bounds[0, 0] - padding, bounds[1, 0] + padding
    y0, y1 = bounds[0, 1] - padding, bounds[1, 1] + padding
    z = 0.0
    return go.Mesh3d(
        x=[x0, x1, x1, x0],
        y=[y0, y0, y1, y1],
        z=[z, z, z, z],
        i=[0, 0],
        j=[1, 2],
        k=[2, 3],
        color="#d9d1c7",
        opacity=0.45,
        name=name,
        hoverinfo="skip",
    )


def _scatter_segments(go, start_points: np.ndarray, end_points: np.ndarray, name: str, color: str, width: int = 3):
    x: list[float | None] = []
    y: list[float | None] = []
    z: list[float | None] = []
    for start, end in zip(start_points, end_points):
        x.extend([float(start[0]), float(end[0]), None])
        y.extend([float(start[1]), float(end[1]), None])
        z.extend([float(start[2]), float(end[2]), None])
    return go.Scatter3d(
        x=x,
        y=y,
        z=z,
        mode="lines",
        line=dict(color=color, width=width),
        name=name,
        hoverinfo="skip",
    )


def _linear_move_segments(go, moves: list[LinearMove], predicate, name: str, color: str, width: int = 4, dash: str = "solid"):
    x: list[float | None] = []
    y: list[float | None] = []
    z: list[float | None] = []
    for move in moves:
        if not predicate(move):
            continue
        x.extend([float(move.start[0]), float(move.end[0]), None])
        y.extend([float(move.start[1]), float(move.end[1]), None])
        z.extend([float(move.start[2]), float(move.end[2]), None])
    return go.Scatter3d(
        x=x,
        y=y,
        z=z,
        mode="lines",
        line=dict(color=color, width=width, dash=dash),
        name=name,
        hoverinfo="skip",
    )


def _multi_axis_segments(go, moves: list[MultiAxisMove], predicate, name: str, color: str, width: int = 5, dash: str = "solid"):
    x: list[float | None] = []
    y: list[float | None] = []
    z: list[float | None] = []
    previous: np.ndarray | None = None
    for move in moves:
        current = np.array([move.x, move.y, move.z], dtype=np.float64)
        if previous is not None and predicate(move):
            x.extend([float(previous[0]), float(current[0]), None])
            y.extend([float(previous[1]), float(current[1]), None])
            z.extend([float(previous[2]), float(current[2]), None])
        previous = current
    return go.Scatter3d(
        x=x,
        y=y,
        z=z,
        mode="lines",
        line=dict(color=color, width=width, dash=dash),
        name=name,
        hoverinfo="skip",
    )


def _toolpath_markers(go, moves: list[MultiAxisMove], name: str, color_values: np.ndarray, color_title: str):
    points = np.array([[move.x, move.y, move.z] for move in moves], dtype=np.float64)
    mask = np.array([move.e is not None and move.e > 0.0 for move in moves], dtype=bool)
    if not np.any(mask):
        mask[:] = True
    sample = _sample_indices(int(np.sum(mask)), 1800)
    sampled_points = points[mask][sample]
    sampled_values = color_values[mask][sample]
    return go.Scatter3d(
        x=sampled_points[:, 0],
        y=sampled_points[:, 1],
        z=sampled_points[:, 2],
        mode="markers",
        marker=dict(
            size=3,
            color=sampled_values,
            colorscale="Turbo",
            colorbar=dict(title=color_title, len=0.65),
            opacity=0.9,
        ),
        name=name,
        hovertemplate="X=%{x:.2f}<br>Y=%{y:.2f}<br>Z=%{z:.2f}<br>" + color_title + "=%{marker.color:.2f}<extra></extra>",
    )


def _normal_segments(go, moves: list[MultiAxisMove], length_mm: float = 2.5):
    sample_indices = _sample_indices(len(moves), 240)
    starts = []
    ends = []
    for index in sample_indices:
        move = moves[int(index)]
        if move.surface_normal is None:
            continue
        normal = np.asarray(move.surface_normal, dtype=np.float64)
        norm = np.linalg.norm(normal)
        if norm < 1e-9:
            continue
        start = np.array([move.x, move.y, move.z], dtype=np.float64)
        end = start + length_mm * (normal / norm)
        starts.append(start)
        ends.append(end)
    if not starts:
        return None
    return _scatter_segments(go, np.asarray(starts), np.asarray(ends), "Surface normals", "#146c94", width=3)


def _gradient_cones(go, volume: VolumeMesh, field: PrintabilityField):
    sample = _sample_indices(len(volume.cell_centers), 320)
    centers = volume.cell_centers[sample]
    gradients = field.cell_gradients[sample]
    magnitudes = np.linalg.norm(gradients, axis=1)
    keep = magnitudes > 1e-9
    centers = centers[keep]
    gradients = gradients[keep]
    if len(centers) == 0:
        return None
    return go.Cone(
        x=centers[:, 0],
        y=centers[:, 1],
        z=centers[:, 2],
        u=gradients[:, 0],
        v=gradients[:, 1],
        w=gradients[:, 2],
        sizemode="absolute",
        sizeref=max(float(np.max(np.linalg.norm(gradients, axis=1))), 1e-6) / 10.0,
        colorscale="Tealgrn",
        showscale=False,
        opacity=0.55,
        name="grad(phi)",
        hoverinfo="skip",
    )


def _displacement_vectors(go, deformation: DeformationField):
    sample = _sample_indices(len(deformation.original_vertices), 700)
    start_points = deformation.original_vertices[sample]
    end_points = deformation.deformed_vertices[sample]
    return _scatter_segments(go, start_points, end_points, "Vertex displacement", "#e28743", width=2)


def _hotspot_trace(go, moves: list[MultiAxisMove], hotspots: list[dict[str, float | int]]):
    hotspot_indices = [int(item["index"]) for item in hotspots if 0 <= int(item["index"]) < len(moves)]
    if not hotspot_indices:
        return None
    points = np.array([[moves[index].x, moves[index].y, moves[index].z] for index in hotspot_indices], dtype=np.float64)
    scores = np.array([float(item["score"]) for item in hotspots[: len(points)]], dtype=np.float64)
    return go.Scatter3d(
        x=points[:, 0],
        y=points[:, 1],
        z=points[:, 2],
        mode="markers",
        marker=dict(size=6, color=scores, colorscale="YlOrRd", symbol="diamond", opacity=0.95),
        name="Risk hotspots",
        hovertemplate="Hotspot %{text}<br>Score=%{marker.color:.2f}<extra></extra>",
        text=[str(index) for index in hotspot_indices],
    )


def _scene_layout(fig, scene_name: str):
    fig.update_layout(
        {
            scene_name: dict(
                xaxis=dict(title="X (mm)", backgroundcolor="#fbf8f3"),
                yaxis=dict(title="Y (mm)", backgroundcolor="#fbf8f3"),
                zaxis=dict(title="Z (mm)", backgroundcolor="#fbf8f3"),
                aspectmode="data",
                bgcolor="#fbf8f3",
                camera=dict(eye=dict(x=1.65, y=1.45, z=1.05)),
            )
        }
    )


def plot_scalar_field(volume: VolumeMesh, phi_values: np.ndarray):
    go, _, _ = _require_plotly()
    fig = go.Figure(
        data=[
            go.Scatter3d(
                x=volume.cell_centers[:, 0],
                y=volume.cell_centers[:, 1],
                z=volume.cell_centers[:, 2],
                mode="markers",
                marker=dict(size=3, color=phi_values, colorscale="Viridis", opacity=0.78),
                name="phi",
            )
        ]
    )
    fig.update_layout(title="Printability Distance Field", paper_bgcolor="#fbf8f3", scene_aspectmode="data")
    return fig


def plot_mesh_pair(original_mesh, deformed_mesh):
    go, _, _ = _require_plotly()
    fig = go.Figure()
    fig.add_trace(_mesh_trace(go, original_mesh, "Original", "#2f5d8a", 0.18))
    fig.add_trace(_mesh_trace(go, deformed_mesh, "Deformed", "#d26a32", 0.38))
    fig.update_layout(title="Original vs Deformed Geometry", paper_bgcolor="#fbf8f3", scene_aspectmode="data")
    return fig


def plot_toolpath(moves: list[MultiAxisMove]):
    go, _, _ = _require_plotly()
    fig = go.Figure()
    tilt_deg = np.degrees(np.array([move.b for move in moves], dtype=np.float64))
    fig.add_trace(_multi_axis_segments(go, moves, lambda move: move.e is not None and move.e > 0.0, "Printing path", "#d26a32"))
    fig.add_trace(_multi_axis_segments(go, moves, lambda move: move.e is None or move.e <= 0.0, "Travel path", "#707070", width=3, dash="dot"))
    fig.add_trace(_toolpath_markers(go, moves, "Tilt samples", tilt_deg, "B tilt (deg)"))
    fig.update_layout(title="Hybrid Toolpath", paper_bgcolor="#fbf8f3", scene_aspectmode="data")
    return fig


def _build_overview_figure(
    original_mesh,
    deformed_mesh,
    volume: VolumeMesh,
    field: PrintabilityField,
    deformation: DeformationField,
    hybrid_moves: list[MultiAxisMove],
    summary: dict[str, object],
):
    go, _, make_subplots = _require_plotly()
    fig = make_subplots(
        rows=2,
        cols=2,
        specs=[[{"type": "scene"}, {"type": "scene"}], [{"type": "scene"}, {"type": "scene"}]],
        subplot_titles=(
            "Original STL and Build Envelope",
            "Volumetric Printability Field",
            "Deformation Overlay",
            "Recovered Hybrid Toolpath",
        ),
        horizontal_spacing=0.03,
        vertical_spacing=0.06,
    )

    fig.add_trace(_bed_plane_trace(go, original_mesh), row=1, col=1)
    fig.add_trace(_mesh_trace(go, original_mesh, "Original STL", "#315d8a", 0.38), row=1, col=1)

    phi_sample = _sample_indices(len(volume.cell_centers), 2500)
    fig.add_trace(
        go.Scatter3d(
            x=volume.cell_centers[phi_sample, 0],
            y=volume.cell_centers[phi_sample, 1],
            z=volume.cell_centers[phi_sample, 2],
            mode="markers",
            marker=dict(
                size=3,
                color=field.phi_cells[phi_sample],
                colorscale="Viridis",
                opacity=0.75,
                colorbar=dict(title="phi (mm)", len=0.65),
            ),
            name="Cell centers",
            hovertemplate="phi=%{marker.color:.2f}<extra></extra>",
        ),
        row=1,
        col=2,
    )
    bottom = volume.cell_centers[volume.bottom_mask]
    fig.add_trace(
        go.Scatter3d(
            x=bottom[:, 0],
            y=bottom[:, 1],
            z=bottom[:, 2],
            mode="markers",
            marker=dict(size=4, color="#b22222", opacity=0.9),
            name="Bed-connected cells",
            hoverinfo="skip",
        ),
        row=1,
        col=2,
    )
    gradient_trace = _gradient_cones(go, volume, field)
    if gradient_trace is not None:
        fig.add_trace(gradient_trace, row=1, col=2)

    fig.add_trace(_mesh_trace(go, original_mesh, "Original", "#315d8a", 0.14), row=2, col=1)
    fig.add_trace(_mesh_trace(go, deformed_mesh, "Deformed", "#d26a32", 0.42), row=2, col=1)
    fig.add_trace(_displacement_vectors(go, deformation), row=2, col=1)

    fig.add_trace(_mesh_trace(go, original_mesh, "Printed shape", "#315d8a", 0.12), row=2, col=2)
    fig.add_trace(_multi_axis_segments(go, hybrid_moves, lambda move: move.e is not None and move.e > 0.0, "Printing path", "#d26a32"), row=2, col=2)
    fig.add_trace(_multi_axis_segments(go, hybrid_moves, lambda move: move.e is None or move.e <= 0.0, "Travel path", "#7a7a7a", width=3, dash="dot"), row=2, col=2)
    fig.add_trace(
        _toolpath_markers(
            go,
            hybrid_moves,
            "Tilt-colored samples",
            np.degrees(np.array([move.b for move in hybrid_moves], dtype=np.float64)),
            "B tilt (deg)",
        ),
        row=2,
        col=2,
    )
    hotspot_trace = _hotspot_trace(go, hybrid_moves, list(summary.get("risk_hotspots", [])))
    if hotspot_trace is not None:
        fig.add_trace(hotspot_trace, row=2, col=2)
    normal_trace = _normal_segments(go, hybrid_moves)
    if normal_trace is not None:
        fig.add_trace(normal_trace, row=2, col=2)

    fig.update_layout(
        height=980,
        title="Hybrid STL Process Overview",
        paper_bgcolor="#fbf8f3",
        plot_bgcolor="#fbf8f3",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0.0),
        margin=dict(l=10, r=10, t=70, b=10),
    )
    for scene_name in ("scene", "scene2", "scene3", "scene4"):
        _scene_layout(fig, scene_name)
    return fig


def _build_diagnostics_figure(
    deformed_mesh,
    deformed_moves: list[LinearMove],
    original_mesh,
    hybrid_moves: list[MultiAxisMove],
    summary: dict[str, object],
):
    go, _, make_subplots = _require_plotly()
    fig = make_subplots(
        rows=2,
        cols=2,
        specs=[
            [{"type": "scene"}, {"type": "scene"}],
            [{"type": "xy"}, {"type": "xy", "secondary_y": True}],
        ],
        subplot_titles=(
            "Deformed Mesh Slice Path",
            "Final Hybrid Path on Original Geometry",
            "Rotary Axis History",
            "Feedrate and Clearance History",
        ),
        horizontal_spacing=0.08,
        vertical_spacing=0.12,
    )

    fig.add_trace(_mesh_trace(go, deformed_mesh, "Deformed mesh", "#d26a32", 0.18), row=1, col=1)
    fig.add_trace(_linear_move_segments(go, deformed_moves, lambda move: move.is_printing, "Planar print path", "#0f8a8d"), row=1, col=1)
    fig.add_trace(_linear_move_segments(go, deformed_moves, lambda move: move.is_travel, "Planar travel", "#7a7a7a", width=3, dash="dot"), row=1, col=1)

    fig.add_trace(_mesh_trace(go, original_mesh, "Original geometry", "#315d8a", 0.14), row=1, col=2)
    fig.add_trace(_multi_axis_segments(go, hybrid_moves, lambda move: move.e is not None and move.e > 0.0, "Hybrid print path", "#d26a32"), row=1, col=2)
    fig.add_trace(_multi_axis_segments(go, hybrid_moves, lambda move: move.e is None or move.e <= 0.0, "Hybrid travel", "#7a7a7a", width=3, dash="dot"), row=1, col=2)

    index = np.arange(len(hybrid_moves), dtype=np.int64)
    a_deg = np.degrees(np.array([move.a for move in hybrid_moves], dtype=np.float64))
    b_deg = np.degrees(np.array([move.b for move in hybrid_moves], dtype=np.float64))
    clearance = np.array([np.nan if move.clearance_mm is None else move.clearance_mm for move in hybrid_moves], dtype=np.float64)
    feed = np.array([move.feed_mm_min for move in hybrid_moves], dtype=np.float64)

    fig.add_trace(go.Scatter(x=index, y=a_deg, mode="lines", line=dict(color="#315d8a", width=2), name="A bed rotation"), row=2, col=1)
    fig.add_trace(go.Scatter(x=index, y=b_deg, mode="lines", line=dict(color="#d26a32", width=2), name="B tool tilt"), row=2, col=1)

    hotspots = list(summary.get("risk_hotspots", []))[:10]
    hotspot_indices = [int(item["index"]) for item in hotspots if 0 <= int(item["index"]) < len(hybrid_moves)]
    if hotspot_indices:
        fig.add_trace(
            go.Scatter(
                x=hotspot_indices,
                y=b_deg[hotspot_indices],
                mode="markers",
                marker=dict(size=8, color="#b22222", symbol="diamond"),
                name="Top hotspots",
            ),
            row=2,
            col=1,
        )

    fig.add_trace(go.Scatter(x=index, y=feed, mode="lines", line=dict(color="#207561", width=2), name="Feed (mm/min)"), row=2, col=2, secondary_y=False)
    fig.add_trace(go.Scatter(x=index, y=clearance, mode="lines", line=dict(color="#8b5e34", width=2), name="Clearance (mm)"), row=2, col=2, secondary_y=True)
    if hotspot_indices:
        fig.add_trace(
            go.Scatter(
                x=hotspot_indices,
                y=clearance[hotspot_indices],
                mode="markers",
                marker=dict(size=8, color="#b22222", symbol="x"),
                name="Clearance hotspots",
            ),
            row=2,
            col=2,
            secondary_y=True,
        )

    fig.update_xaxes(title_text="Move index", row=2, col=1)
    fig.update_yaxes(title_text="Angle (deg)", row=2, col=1)
    fig.update_xaxes(title_text="Move index", row=2, col=2)
    fig.update_yaxes(title_text="Feed (mm/min)", row=2, col=2, secondary_y=False)
    fig.update_yaxes(title_text="Clearance (mm)", row=2, col=2, secondary_y=True)

    fig.update_layout(
        height=980,
        title="Pipeline Diagnostics",
        paper_bgcolor="#fbf8f3",
        plot_bgcolor="#fbf8f3",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0.0),
        margin=dict(l=10, r=10, t=70, b=10),
    )
    for scene_name in ("scene", "scene2"):
        _scene_layout(fig, scene_name)
    return fig


def _summary_cards(summary: dict[str, object]) -> str:
    cards = [
        ("Volume cells", f"{int(summary.get('cell_count', 0)):,}"),
        ("Surface faces", f"{int(summary.get('surface_face_count', 0)):,}"),
        ("Max phi", f"{float(summary.get('printability_distance_max', 0.0)):.2f} mm"),
        ("Blend alpha", f"{float(summary.get('blend_alpha', 0.0)):.3f}"),
        ("Min signed volume ratio", f"{float(summary.get('min_signed_volume_ratio', 0.0)):.3f}"),
        ("Max displacement", f"{float(summary.get('max_displacement_mm', 0.0)):.2f} mm"),
    ]
    return "\n".join(
        f'<div class="card"><div class="label">{escape(label)}</div><div class="value">{escape(value)}</div></div>'
        for label, value in cards
    )


def _hotspot_rows(summary: dict[str, object]) -> str:
    rows = []
    for item in list(summary.get("risk_hotspots", []))[:10]:
        rows.append(
            "<tr>"
            f"<td>{int(item['index'])}</td>"
            f"<td>{float(item['score']):.3f}</td>"
            "</tr>"
        )
    if not rows:
        rows.append("<tr><td colspan='2'>No hotspots detected.</td></tr>")
    return "\n".join(rows)


def generate_pipeline_report(
    output_path: str | Path,
    original_mesh,
    volume: VolumeMesh,
    field: PrintabilityField,
    deformation: DeformationField,
    deformed_mesh,
    deformed_moves: list[LinearMove],
    hybrid_moves: list[MultiAxisMove],
    summary: dict[str, object],
    title: str = "Hybrid Multi-Axis STL Process Report",
) -> Path:
    _, pio, _ = _require_plotly()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    overview = _build_overview_figure(original_mesh, deformed_mesh, volume, field, deformation, hybrid_moves, summary)
    diagnostics = _build_diagnostics_figure(deformed_mesh, deformed_moves, original_mesh, hybrid_moves, summary)

    artifact_rows = "\n".join(
        f"<li><span>{escape(label)}</span><code>{escape(str(summary.get(key, '')))}</code></li>"
        for label, key in (
            ("Input STL", "input_stl"),
            ("Deformed STL", "deformed_stl"),
            ("Planar sliced G-code", "sliced_gcode"),
            ("Hybrid multi-axis G-code", "multi_axis_gcode"),
        )
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(title)}</title>
  <style>
    :root {{
      --bg: #f6f1e8;
      --panel: #fffaf2;
      --ink: #1f2933;
      --muted: #5b6975;
      --accent: #d26a32;
      --accent-2: #315d8a;
      --line: #d9cfc1;
      --shadow: 0 18px 45px rgba(62, 46, 32, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", "Aptos", "Trebuchet MS", sans-serif;
      background:
        radial-gradient(circle at top left, rgba(49, 93, 138, 0.11), transparent 28%),
        radial-gradient(circle at top right, rgba(210, 106, 50, 0.10), transparent 24%),
        var(--bg);
      color: var(--ink);
    }}
    .shell {{
      max-width: 1440px;
      margin: 0 auto;
      padding: 32px 24px 56px;
    }}
    .hero {{
      background: linear-gradient(135deg, rgba(255, 250, 242, 0.96), rgba(244, 236, 224, 0.92));
      border: 1px solid rgba(49, 93, 138, 0.12);
      border-radius: 28px;
      box-shadow: var(--shadow);
      padding: 28px 30px;
      margin-bottom: 22px;
    }}
    .hero h1 {{
      margin: 0 0 8px;
      font-size: clamp(1.9rem, 2.8vw, 3rem);
      letter-spacing: -0.03em;
    }}
    .hero p {{
      margin: 0;
      color: var(--muted);
      max-width: 960px;
      line-height: 1.55;
    }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin: 22px 0 26px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid rgba(49, 93, 138, 0.10);
      border-radius: 20px;
      padding: 16px 18px;
      box-shadow: var(--shadow);
    }}
    .label {{
      color: var(--muted);
      font-size: 0.88rem;
      margin-bottom: 8px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    .value {{
      font-size: 1.45rem;
      font-weight: 700;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 2.2fr 1fr;
      gap: 18px;
      margin-bottom: 22px;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid rgba(49, 93, 138, 0.10);
      border-radius: 22px;
      box-shadow: var(--shadow);
      padding: 18px;
    }}
    .panel h2 {{
      margin: 0 0 12px;
      font-size: 1.05rem;
      letter-spacing: -0.02em;
    }}
    .panel p, .panel li {{
      color: var(--muted);
      line-height: 1.55;
    }}
    .panel ul {{
      margin: 0;
      padding-left: 18px;
    }}
    .panel code {{
      display: block;
      white-space: normal;
      word-break: break-word;
      padding: 8px 10px;
      border-radius: 12px;
      background: rgba(49, 93, 138, 0.06);
      color: var(--ink);
      margin-top: 5px;
    }}
    .artifact-list {{
      list-style: none;
      padding: 0;
      margin: 0;
      display: grid;
      gap: 10px;
    }}
    .artifact-list li span {{
      display: block;
      font-weight: 600;
      margin-bottom: 4px;
      color: var(--ink);
    }}
    .figure {{
      background: var(--panel);
      border: 1px solid rgba(49, 93, 138, 0.10);
      border-radius: 22px;
      box-shadow: var(--shadow);
      padding: 10px;
      margin-bottom: 22px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.95rem;
    }}
    th, td {{
      text-align: left;
      padding: 10px 8px;
      border-bottom: 1px solid var(--line);
    }}
    th {{
      color: var(--muted);
      font-weight: 600;
    }}
    @media (max-width: 1100px) {{
      .grid {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
  <div class="shell">
    <section class="hero">
      <h1>{escape(title)}</h1>
      <p>
        This report visualizes the full non-planar printing workflow: original STL normalization,
        volumetric printability analysis, deformation into slicer-friendly geometry, and inverse
        recovery of a multi-axis toolpath with bed rotation, tool tilt, clearance, and feed diagnostics.
      </p>
    </section>

    <section class="cards">
      {_summary_cards(summary)}
    </section>

    <section class="grid">
      <div class="panel">
        <h2>Process Notes</h2>
        <ul>
          <li>The STL is centered in XY and dropped to the build plate before volumetric processing.</li>
          <li>The printability field <code>phi</code> is a graph shortest-path distance from each tetrahedral cell to bed-connected material.</li>
          <li>The deformation field is piecewise-affine, smoothness-regularized, and blended back toward identity if tetrahedral foldover risk is detected.</li>
          <li>The recovered hybrid toolpath visualizes <code>A</code> bed rotation and <code>B</code> tool tilt in the original geometry frame.</li>
        </ul>
      </div>

      <div class="panel">
        <h2>Artifacts</h2>
        <ul class="artifact-list">
          {artifact_rows}
        </ul>
      </div>
    </section>

    <section class="figure">
      {pio.to_html(overview, full_html=False, include_plotlyjs="inline", config={"responsive": True, "displaylogo": False})}
    </section>

    <section class="grid">
      <div class="panel">
        <h2>Risk Hotspots</h2>
        <table>
          <thead>
            <tr><th>Move Index</th><th>Score</th></tr>
          </thead>
          <tbody>
            {_hotspot_rows(summary)}
          </tbody>
        </table>
      </div>
      <div class="panel">
        <h2>Interpretation</h2>
        <p>
          Hotspots combine low nozzle clearance and sharp rotary changes. They are not hard failures,
          but they are the first places to inspect if you want to tune deformation strength, tilt limits,
          or motion smoothing.
        </p>
        <p>
          The diagnostics figure below links those hotspots to actual <code>A/B</code> axis history,
          feed scheduling, and clearance evolution along the path.
        </p>
      </div>
    </section>

    <section class="figure">
      {pio.to_html(diagnostics, full_html=False, include_plotlyjs=False, config={"responsive": True, "displaylogo": False})}
    </section>
  </div>
</body>
</html>
"""

    output_path.write_text(html, encoding="utf-8")
    return output_path
