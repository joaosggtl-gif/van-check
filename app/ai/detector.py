import logging
from pathlib import Path

import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)

DAMAGE_CLASSES = ["scratch", "dent", "broken_light", "crack", "paint_damage"]

_model = None
_using_custom_model = False


def _get_model():
    """Lazy-load the YOLOv8 model."""
    global _model, _using_custom_model
    if _model is not None:
        return _model

    model_path = Path(settings.MODEL_PATH)
    if not model_path.exists():
        logger.warning(
            "Model file not found at %s. Using default YOLOv8n for demo. "
            "Train a custom model for actual damage detection.",
            model_path,
        )
        from ultralytics import YOLO
        _model = YOLO("yolov8n.pt")
        _using_custom_model = False
        return _model

    from ultralytics import YOLO
    _model = YOLO(str(model_path))
    _using_custom_model = True
    return _model


def detect_damage(image: np.ndarray) -> list[dict]:
    """Run YOLOv8 inference on an image and return detections.

    Returns a list of dicts with keys:
        - damage_type: str
        - confidence: float
        - bbox: (x1, y1, x2, y2) normalized to [0, 1]
        - class_id: int
    """
    model = _get_model()
    h, w = image.shape[:2]

    results = model(image, conf=settings.CONFIDENCE_THRESHOLD, verbose=False)

    detections = []
    for result in results:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            # Normalize to [0, 1]
            bbox = (x1 / w, y1 / h, x2 / w, y2 / h)

            # Map class ID to damage type
            if _using_custom_model:
                if cls_id < len(DAMAGE_CLASSES):
                    damage_type = DAMAGE_CLASSES[cls_id]
                else:
                    damage_type = f"class_{cls_id}"
            else:
                # Fallback model: use the model's own class names (e.g. COCO)
                damage_type = model.names.get(cls_id, f"class_{cls_id}")

            detections.append({
                "damage_type": damage_type,
                "confidence": conf,
                "bbox": bbox,
                "class_id": cls_id,
            })

    return detections
