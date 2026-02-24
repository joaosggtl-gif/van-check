import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.ai.annotator import annotate_image
from app.ai.comparator import compare_detections, db_damages_to_detections
from app.ai.detector import detect_damage
from app.ai.preprocessing import preprocess_image
from app.ai.severity import classify_severity
from app.config import settings
from app.models.damage import Damage
from app.services.inspection_service import (
    get_inspection,
    get_previous_inspection,
    update_inspection_status,
)
from app.services.upload_service import get_images_for_inspection

logger = logging.getLogger(__name__)


def _get_previous_damages_by_image(db: Session, inspection_id: int) -> dict[int, list[Damage]]:
    """Load all damages from a previous inspection, grouped by image_id."""
    damages = (
        db.query(Damage)
        .filter(Damage.inspection_id == inspection_id)
        .all()
    )
    by_image: dict[int, list[Damage]] = {}
    for d in damages:
        by_image.setdefault(d.image_id, []).append(d)
    return by_image


def run_comparison(db: Session, inspection_id: int) -> dict:
    inspection = get_inspection(db, inspection_id)
    if not inspection:
        raise ValueError(f"Inspection {inspection_id} not found")

    update_inspection_status(db, inspection_id, "processing")

    current_images = get_images_for_inspection(db, inspection_id)
    previous = get_previous_inspection(db, inspection.vehicle_id, inspection_id)

    is_baseline = previous is None

    # Build lookup for previous inspection's images (by angle) and damages (by image_id)
    prev_image_by_angle = {}
    prev_damages_by_image = {}
    if previous:
        prev_images = get_images_for_inspection(db, previous.id)
        prev_image_by_angle = {img.angle: img for img in prev_images}
        prev_damages_by_image = _get_previous_damages_by_image(db, previous.id)

    all_damages: list[Damage] = []
    annotated_paths: list[str] = []

    for current_img in current_images:
        current_preprocessed = preprocess_image(current_img.storage_path)
        current_detections = detect_damage(current_preprocessed)

        if is_baseline:
            # First inspection: all damages are pre-existing (baseline)
            comparison = [
                {
                    "damage_type": det["damage_type"],
                    "confidence": det["confidence"],
                    "bbox": det["bbox"],
                    "is_new": False,
                    "is_baseline": True,
                    "matched_id": None,
                }
                for det in current_detections
            ]
        else:
            # Subsequent inspection: compare against saved DB damages
            prev_img = prev_image_by_angle.get(current_img.angle)
            if prev_img and prev_img.id in prev_damages_by_image:
                prev_detections = db_damages_to_detections(
                    prev_damages_by_image[prev_img.id]
                )
            else:
                prev_detections = []

            comparison = compare_detections(current_detections, prev_detections)

        for det in comparison:
            severity = classify_severity(
                det["damage_type"],
                det["bbox"],
                current_preprocessed.shape[:2] if hasattr(current_preprocessed, "shape") else (0, 0),
            )
            damage = Damage(
                inspection_id=inspection_id,
                image_id=current_img.id,
                damage_type=det["damage_type"],
                is_new=det["is_new"],
                severity=severity,
                confidence=det["confidence"],
                bbox_x1=det["bbox"][0],
                bbox_y1=det["bbox"][1],
                bbox_x2=det["bbox"][2],
                bbox_y2=det["bbox"][3],
                location_description=f"{current_img.angle} view",
                matched_previous_damage_id=det.get("matched_id"),
            )
            db.add(damage)
            all_damages.append(damage)

        annotated_dir = Path(settings.ANNOTATED_DIR) / str(inspection_id)
        annotated_dir.mkdir(parents=True, exist_ok=True)
        annotated_path = str(annotated_dir / f"{current_img.angle}_annotated.jpg")
        annotate_image(current_img.storage_path, comparison, annotated_path)
        current_img.annotated_path = annotated_path
        annotated_paths.append(annotated_path)

    db.commit()
    update_inspection_status(db, inspection_id, "completed")

    new_count = sum(1 for d in all_damages if d.is_new)
    return {
        "inspection_id": inspection_id,
        "vehicle_id": inspection.vehicle_id,
        "total_damages": len(all_damages),
        "new_damages": new_count,
        "existing_damages": len(all_damages) - new_count,
        "annotated_images": annotated_paths,
    }
