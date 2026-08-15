from __future__ import annotations

import math

from .types import DeformationStats, MultiAxisMove, VolumeMesh


def summarize_failure_risks(
    volume: VolumeMesh,
    deformation: DeformationStats,
    moves: list[MultiAxisMove],
    clearance_threshold_mm: float = 1.0,
) -> dict[str, object]:
    hotspots: list[dict[str, float | int]] = []
    for index, move in enumerate(moves):
        score = 0.0
        if move.clearance_mm is not None and move.clearance_mm < clearance_threshold_mm:
            score += (clearance_threshold_mm - move.clearance_mm) * 2.0
        if index > 0:
            da = abs(math.degrees(move.a - moves[index - 1].a))
            db = abs(math.degrees(move.b - moves[index - 1].b))
            score += 0.02 * da + 0.05 * db
        if score > 1.0:
            hotspots.append({"index": index, "score": round(score, 3)})

    hotspots = sorted(hotspots, key=lambda item: item["score"], reverse=True)[:20]
    return {
        "volume_cells": int(len(volume.tetrahedra)),
        "blend_alpha": deformation.blend_alpha,
        "min_signed_volume_ratio": deformation.min_signed_volume_ratio,
        "max_displacement_mm": deformation.max_displacement_mm,
        "risk_hotspots": hotspots,
    }
