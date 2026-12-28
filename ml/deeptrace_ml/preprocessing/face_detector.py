from __future__ import annotations

import cv2
import numpy as np


def _get_haar_cascade() -> cv2.CascadeClassifier | None:
    try:
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        cascade = cv2.CascadeClassifier(cascade_path)
        if cascade.empty():
            return None
        return cascade
    except Exception:
        return None


def _detect_skin_regions(rgb: np.ndarray, min_size_px: int = 64) -> list[tuple[int, int, int, int]]:
    """Fallback heuristic detector for portraits/illustrations when Haar finds zero faces."""
    h, w = rgb.shape[:2]
    ycrcb = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)
    lower = np.array([40, 133, 77], dtype=np.uint8)
    upper = np.array([245, 173, 127], dtype=np.uint8)
    mask = cv2.inRange(ycrcb, lower, upper)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes: list[tuple[int, int, int, int]] = []
    min_area = max(min_size_px * min_size_px, int(0.015 * w * h))
    max_area = int(0.62 * w * h)

    for cnt in sorted(contours, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(cnt)
        if area < min_area or area > max_area:
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        aspect = bw / max(float(bh), 1.0)
        if 0.55 <= aspect <= 1.65:
            boxes.append((x, y, bw, bh))
        if len(boxes) >= 3:
            break
    return boxes


def detect_faces(
    rgb: np.ndarray,
    min_size_px: int = 48,
    expand_ratio: float = 0.20,
) -> list[dict]:
    """Detect faces using OpenCV Haar Cascade with portrait-region fallback."""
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
        detector_used = "ycrcb_portrait_heuristic"
        raw_boxes = _detect_skin_regions(rgb, min_size_px=max(min_size_px, 60))

    # Sort left-to-right, keep up to 6 largest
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
