SEVERITY_MODIFIERS = {
    "scratch": 0.0,
    "dent": 0.2,
    "broken_light": 0.4,
    "crack": 0.3,
    "paint_damage": 0.1,
}


def classify_severity(
    damage_type: str,
    bbox: tuple[float, ...],
    image_shape: tuple[int, ...],
) -> str:
    """Classify damage severity based on bounding box area ratio and damage type.

    Returns: "minor", "moderate", or "severe"
    """
    bbox_w = bbox[2] - bbox[0]
    bbox_h = bbox[3] - bbox[1]
    area_ratio = bbox_w * bbox_h  # Already normalized to [0, 1]

    modifier = SEVERITY_MODIFIERS.get(damage_type, 0.0)
    score = area_ratio + modifier

    if score > 0.15:
        return "severe"
    elif score > 0.05:
        return "moderate"
    else:
        return "minor"
