from __future__ import annotations

import cv2
import numpy as np


def extract_suspicious_regions(
    cnn_map: np.ndarray,
    vit_map: np.ndarray,
    ela_map: np.ndarray,
    threshold: float = 0.56,
    max_regions: int = 8,
    frame_index: int = 0,
    timestamp_sec: float = 0.0,
) -> list[dict]:
    """Extract normalized bounding boxes for elevated heatmap clusters."""
    h, w = cnn_map.shape[:2]
    fused = np.clip(0.42 * cnn_map + 0.36 * vit_map + 0.22 * ela_map, 0.0, 1.0).astype(np.float32)

    dyn_thresh = max(threshold, float(np.percentile(fused, 84)))
    mask = (fused >= dyn_thresh).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = int(0.008 * w * h)
    candidates: list[dict] = []

    for cnt in sorted(contours, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        c_mean = float(cnn_map[y : y + bh, x : x + bw].mean())
        v_mean = float(vit_map[y : y + bh, x : x + bw].mean())
        e_mean = float(ela_map[y : y + bh, x : x + bw].mean())
        r_score = float(fused[y : y + bh, x : x + bw].mean())

        if e_mean >= c_mean and e_mean >= v_mean:
            artifact_type = "compression_mismatch"
            label = "ELA Residual Cluster"
            explanation = "Localized JPEG recompression error exceeds surrounding image baseline."
        elif v_mean >= c_mean:
            artifact_type = "attention_hotspot"
            label = "ViT Attention Hotspot"
            explanation = "Patch descriptor diverges from global lighting/texture distribution."
        else:
            artifact_type = "blending_boundary"
            label = "Spatial Residual Anomaly"
            explanation = "High-pass residual variance shifts sharply along this region boundary."

        candidates.append(
            {
                "label": label,
                "artifact_type": artifact_type,
                "x": round(x / max(w, 1), 4),
                "y": round(y / max(h, 1), 4),
                "width": round(bw / max(w, 1), 4),
                "height": round(bh / max(h, 1), 4),
                "score": round(float(np.clip(r_score, 0.05, 0.99)), 4),
                "frame_index": frame_index,
                "timestamp_sec": timestamp_sec,
                "explanation": explanation,
            }
        )
        if len(candidates) >= max_regions:
            break

    # If the frame is uniform with no region passing threshold, report top peak patch as informational
    if not candidates:
        k = max(16, min(h, w) // 5)
        blurred = cv2.blur(fused, (k, k))
        _, max_val, _, max_loc = cv2.minMaxLoc(blurred)
        cx, cy = max_loc
        x0 = max(0, cx - k // 2)
        y0 = max(0, cy - k // 2)
        bw = min(k, w - x0)
        bh = min(k, h - y0)
        candidates.append(
            {
                "label": "Peak Variance Zone",
                "artifact_type": "texture_smoothing",
                "x": round(x0 / max(w, 1), 4),
                "y": round(y0 / max(h, 1), 4),
                "width": round(bw / max(w, 1), 4),
                "height": round(bh / max(h, 1), 4),
                "score": round(float(np.clip(max_val, 0.05, 0.95)), 4),
                "frame_index": frame_index,
                "timestamp_sec": timestamp_sec,
                "explanation": "Highest relative combined saliency zone (informational low-contrast peak).",
            }
        )
    return candidates
