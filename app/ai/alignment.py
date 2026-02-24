import logging

import cv2
import numpy as np

logger = logging.getLogger(__name__)

MIN_MATCH_COUNT = 10


def _find_matches_orb(img1: np.ndarray, img2: np.ndarray) -> tuple[list, list, list]:
    """Find keypoint matches using ORB descriptor."""
    orb = cv2.ORB_create(nfeatures=2000)
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    kp1, des1 = orb.detectAndCompute(gray1, None)
    kp2, des2 = orb.detectAndCompute(gray2, None)

    if des1 is None or des2 is None:
        return [], [], []

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
    matches = bf.knnMatch(des1, des2, k=2)

    good = []
    for m_n in matches:
        if len(m_n) == 2:
            m, n = m_n
            if m.distance < 0.75 * n.distance:
                good.append(m)

    return kp1, kp2, good


def _find_matches_sift(img1: np.ndarray, img2: np.ndarray) -> tuple[list, list, list]:
    """Fallback: find keypoint matches using SIFT descriptor."""
    sift = cv2.SIFT_create()
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    kp1, des1 = sift.detectAndCompute(gray1, None)
    kp2, des2 = sift.detectAndCompute(gray2, None)

    if des1 is None or des2 is None:
        return [], [], []

    bf = cv2.BFMatcher(cv2.NORM_L2, crossCheck=False)
    matches = bf.knnMatch(des1, des2, k=2)

    good = []
    for m_n in matches:
        if len(m_n) == 2:
            m, n = m_n
            if m.distance < 0.75 * n.distance:
                good.append(m)

    return kp1, kp2, good


def align_images(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Align source image to match the perspective of target image.

    Uses ORB keypoint matching with SIFT fallback, then computes
    a homography transform to warp the source.
    """
    kp1, kp2, good_matches = _find_matches_orb(source, target)

    if len(good_matches) < MIN_MATCH_COUNT:
        logger.info("ORB matching insufficient (%d matches), trying SIFT", len(good_matches))
        kp1, kp2, good_matches = _find_matches_sift(source, target)

    if len(good_matches) < MIN_MATCH_COUNT:
        logger.warning(
            "Could not find enough matches (%d < %d), returning source unaligned",
            len(good_matches),
            MIN_MATCH_COUNT,
        )
        return cv2.resize(source, (target.shape[1], target.shape[0]))

    src_pts = np.float32([kp1[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)

    M, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    if M is None:
        logger.warning("Homography computation failed, returning resized source")
        return cv2.resize(source, (target.shape[1], target.shape[0]))

    h, w = target.shape[:2]
    aligned = cv2.warpPerspective(source, M, (w, h))
    return aligned
