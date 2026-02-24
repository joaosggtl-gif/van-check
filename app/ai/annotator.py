import cv2
import numpy as np

from app.utils.image_utils import load_image

# Colors in BGR
NEW_DAMAGE_COLOR = (0, 0, 255)        # Red
EXISTING_DAMAGE_COLOR = (0, 255, 255)  # Yellow
BASELINE_DAMAGE_COLOR = (0, 200, 0)    # Green
LABEL_BG_COLOR = (0, 0, 0)            # Black


def annotate_image(
    image_path: str,
    detections: list[dict],
    output_path: str,
) -> str:
    """Draw bounding boxes on an image and save the annotated version.

    Red boxes = NEW damage, Yellow boxes = existing/old damage.
    """
    img = load_image(image_path)
    h, w = img.shape[:2]

    for det in detections:
        bbox = det["bbox"]
        x1 = int(bbox[0] * w)
        y1 = int(bbox[1] * h)
        x2 = int(bbox[2] * w)
        y2 = int(bbox[3] * h)

        if det.get("is_baseline"):
            color = BASELINE_DAMAGE_COLOR
            thickness = 2
        elif det["is_new"]:
            color = NEW_DAMAGE_COLOR
            thickness = 3
        else:
            color = EXISTING_DAMAGE_COLOR
            thickness = 2

        cv2.rectangle(img, (x1, y1), (x2, y2), color, thickness)

        if det.get("is_baseline"):
            prefix = "BASE "
        elif det["is_new"]:
            prefix = "NEW "
        else:
            prefix = ""
        label = f"{prefix}{det['damage_type']} {det['confidence']:.0%}"
        font_scale = 0.6
        font_thickness = 1
        (text_w, text_h), baseline = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness
        )

        cv2.rectangle(
            img,
            (x1, y1 - text_h - baseline - 4),
            (x1 + text_w, y1),
            LABEL_BG_COLOR,
            -1,
        )
        cv2.putText(
            img,
            label,
            (x1, y1 - baseline - 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            color,
            font_thickness,
            cv2.LINE_AA,
        )

    cv2.imwrite(output_path, img)
    return output_path
