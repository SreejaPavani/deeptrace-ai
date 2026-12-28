from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


def _get_haar_cascade() -> cv2.CascadeClassifier | None:
    candidates = [
        Path(__file__).resolve().parents[1] / "assets" / "haarcascade_frontalface_default.xml",
    ]
    if hasattr(cv2, "data") and hasattr(cv2.data, "haarcascades"):
        candidates.append(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml")

    for cascade_path in candidates:
        try:
            if cascade_path.exists():
                cascade = cv2.CascadeClassifier(str(cascade_path))
                if not cascade.empty():
                    return cascade
        except Exception:
            continue
    return None


def _detect_skin_regions(rgb: np.ndarray, min_size_px: int = 64) -> list[tuple[int, int, int, int]]:
    """Refined HSV+YCrCb skin-tone detector excluding neutral studio backdrops."""
    h, w = rgb.shape[:2]
    ycrcb = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)

    # Human skin occupies a tighter Cr/Cb chroma cluster AND has real saturation (unlike beige/gray walls)
    skin_ycrcb = cv2.inRange(
        ycrcb,
        np.array([45, 138, 84], dtype=np.uint8),
        np.array([245, 175, 126], dtype=np.uint8),
    )
    skin_hsv = cv2.inRange(
        hsv,
        np.array([0, 48, 45], dtype=np.uint8),
        np.array([28, 225, 255], dtype=np.uint8),
    )
    mask = cv2.bitwise_and(skin_ycrcb, skin_hsv)

    # Suppress upper/lower neck & shirt noise slightly with morphology
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k_open)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k_close)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes: list[tuple[int, int, int, int]] = []
    min_area = max(min_size_px * min_size_px, int(0.015 * w * h))
    max_area = int(0.32 * w * h)

    for cnt in sorted(contours, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(cnt)
        if area < min_area or area > max_area:
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        aspect = bw / max(float(bh), 1.0)
        # Exclude full-frame backdrops & overly wide bars
        if bw > w * 0.72 or bh > h * 0.85:
            continue
        if 0.42 <= aspect <= 1.45:
            # Trim neck if bounding box runs very tall below face center
            if bh > bw * 1.22:
                bh = int(bw * 1.15)
            boxes.append((x, y, bw, bh))
        if len(boxes) >= 3:
            break
    return boxes


def detect_faces(
    rgb: np.ndarray,
    min_size_px: int = 48,
    expand_ratio: float = 0.22,
) -> list[dict]:
    """Detect faces using OpenCV Haar Cascade with HSV+YCrCb portrait-region fallback."""
    h, w = rgb.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    gray_eq = cv2.equalizeHist(gray)

    cascade = _get_haar_cascade()
    raw_boxes: list[tuple[int, int, int, int]] = []
    detector_used = "haar_cascade"

    if cascade is not None:
        detected = cascade.detectMultiScale(
            gray_eq,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(min_size_px, min_size_px),
        )
        if len(detected) > 0:
            raw_boxes = [tuple(map(int, b)) for b in detected]

    if not raw_boxes:
        detector_used = "hsv_ycrcb_face_detector"
        raw_boxes = _detect_skin_regions(rgb, min_size_px=max(min_size_px, 60))

    raw_boxes = sorted(raw_boxes, key=lambda b: b[2] * b[3], reverse=True)[:6]
    results: list[dict] = []
    for idx, (x, y, bw, bh) in enumerate(raw_boxes):
        pad_x = int(bw * expand_ratio)
        pad_y = int(bh * expand_ratio)
        x0 = max(0, x - pad_x)
        y0 = max(0, y - pad_y)
        x1 = min(w, x + bw + pad_x)
        y1 = min(h, y + bh + pad_y)
        crop = rgb[y0:y1, x0:x1]
        results.append(
            {
                "face_index": idx,
                "detector": detector_used,
                "px_box": (x0, y0, x1 - x0, y1 - y0),
                "norm_box": {
                    "x": round(x0 / max(w, 1), 4),
                    "y": round(y0 / max(h, 1), 4),
                    "width": round((x1 - x0) / max(w, 1), 4),
                    "height": round((y1 - y0) / max(h, 1), 4),
                },
                "crop": crop,
            }
        )
    return results
