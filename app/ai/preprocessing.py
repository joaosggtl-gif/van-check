import cv2
import numpy as np

from app.utils.image_utils import load_image, resize_image


def apply_clahe(img: np.ndarray) -> np.ndarray:
    """Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) for lighting normalization."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l_channel, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_channel = clahe.apply(l_channel)
    lab = cv2.merge([l_channel, a, b])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def preprocess_image(image_path: str, max_size: int = 1280) -> np.ndarray:
    """Load, resize, and normalize an image for detection."""
    img = load_image(image_path)
    img = resize_image(img, max_size)
    img = apply_clahe(img)
    return img
