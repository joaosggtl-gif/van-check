from __future__ import annotations

from typing import TYPE_CHECKING

from app.config import settings
from app.utils.iou import compute_iou

if TYPE_CHECKING:
    from app.models.damage import Damage


def db_damages_to_detections(damages: list[Damage]) -> list[dict]:
    """Convert Damage DB records into detection dicts for IoU comparison."""
    return [
        {
            "damage_type": d.damage_type,
            "confidence": d.confidence,
            "bbox": (d.bbox_x1, d.bbox_y1, d.bbox_x2, d.bbox_y2),
            "db_id": d.id,
        }
        for d in damages
    ]


def compare_detections(
    current: list[dict],
    previous: list[dict],
) -> list[dict]:
    """Compare current detections against previous ones to identify new damage.

    Uses IoU overlap with same-class matching. Detections from the current image
    that don't sufficiently overlap with any previous detection are marked as new.

    Returns enriched detection dicts with 'is_new' and 'matched_id' fields.
    """
    iou_threshold = settings.IOU_THRESHOLD
    matched_prev = set()
    results = []

    for det in current:
        best_iou = 0.0
        best_match = None

        for i, prev in enumerate(previous):
            if i in matched_prev:
                continue
            if det["damage_type"] != prev["damage_type"]:
                continue

            iou = compute_iou(det["bbox"], prev["bbox"])
            if iou > best_iou:
                best_iou = iou
                best_match = i

        is_new = best_iou < iou_threshold
        matched_id = None
        if not is_new and best_match is not None:
            matched_prev.add(best_match)
            matched_id = previous[best_match].get("db_id", best_match)

        results.append({
            "damage_type": det["damage_type"],
            "confidence": det["confidence"],
            "bbox": det["bbox"],
            "is_new": is_new,
            "matched_id": matched_id,
        })

    return results
