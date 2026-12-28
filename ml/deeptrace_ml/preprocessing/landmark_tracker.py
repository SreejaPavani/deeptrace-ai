from __future__ import annotations

import cv2
import numpy as np


def analyze_face_geometry_and_texture(
    rgb: np.ndarray,
    face_entry: dict,
    prev_face_gray: np.ndarray | None = None,
) -> dict:
    """Measure symmetry, edge-sharpness ratio, color mismatch, and temporal drift on a face crop."""
    x0, y0, bw, bh = face_entry["px_box"]
    h, w = rgb.shape[:2]
    crop = face_entry["crop"]
    if crop.size == 0:
        return {
            "symmetry_score": 0.5,
            "sharpness_ratio": 1.0,
            "color_mismatch_score": 0.0,
            "blink_anomaly_flag": False,
            "lip_sync_variance": 0.0,
            "landmark_drift": 0.0,
            "texture_anomaly": 0.0,
            "notes": "Empty face crop skipped.",
            "gray_resized": None,
        }

    gray_crop = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
    gray_resized = cv2.resize(gray_crop, (128, 128), interpolation=cv2.INTER_AREA)

    # Bilateral luminance symmetry
    left = gray_resized[:, :64].astype(np.float32)
    right = np.fliplr(gray_resized[:, 64:]).astype(np.float32)
    sym_diff = float(np.mean(np.abs(left - right)) / 255.0)
    symmetry_score = float(np.clip(1.0 - sym_diff * 2.1, 0.0, 1.0))

    # Sharpness ratio (face vs surrounding ring)
    face_lap = float(cv2.Laplacian(gray_crop, cv2.CV_64F).var())
    ring_y0, ring_y1 = max(0, y0 - bh // 3), min(h, y0 + bh + bh // 3)
    ring_x0, ring_x1 = max(0, x0 - bw // 3), min(w, x0 + bw + bw // 3)
    bg_patch = cv2.cvtColor(rgb[ring_y0:ring_y1, ring_x0:ring_x1], cv2.COLOR_RGB2GRAY)
    bg_lap = max(float(cv2.Laplacian(bg_patch, cv2.CV_64F).var()), 1.0)
    sharpness_ratio = float(np.clip(face_lap / bg_lap, 0.1, 6.0))

    # Lab color-temperature mismatch between face interior and border ring
    lab_full = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    face_lab = lab_full[y0 : y0 + bh, x0 : x0 + bw]
    outer_mask = np.ones((ring_y1 - ring_y0, ring_x1 - ring_x0), dtype=np.uint8)
    outer_mask[y0 - ring_y0 : y0 - ring_y0 + bh, x0 - ring_x0 : x0 - ring_x0 + bw] = 0
    ring_lab = lab_full[ring_y0:ring_y1, ring_x0:ring_x1]
    if np.any(outer_mask > 0):
        bg_mean = ring_lab[outer_mask > 0].mean(axis=0)
    else:
        bg_mean = face_lab.mean(axis=(0, 1))
    face_mean = face_lab.mean(axis=(0, 1))
    ab_dist = float(np.linalg.norm(face_mean[1:] - bg_mean[1:]))
    color_mismatch_score = float(np.clip(ab_dist / 32.0, 0.0, 1.0))

    # Texture smoothness anomaly (excessively smooth skin patches can hint synthesis)
    hf_energy = float(np.mean(np.abs(cv2.Sobel(gray_resized, cv2.CV_32F, 1, 1, ksize=3))) / 255.0)
    texture_anomaly = float(np.clip(1.0 - hf_energy * 4.5, 0.0, 1.0) * 0.65)

    # Lower-face (mouth zone) & eye-zone gradient variance
    eye_zone = gray_resized[28:58, 16:112]
    mouth_zone = gray_resized[82:114, 28:100]
    eye_var = float(np.var(eye_zone) / (255.0 ** 2))
    mouth_var = float(np.var(mouth_zone) / (255.0 ** 2))
    blink_anomaly_flag = eye_var < 0.008 and sharpness_ratio > 1.35
    lip_sync_variance = float(np.clip(mouth_var * 12.0, 0.0, 1.0))

    # Temporal landmark/pixel drift across consecutive sampled video frames
    landmark_drift = 0.0
    if prev_face_gray is not None:
        flow_diff = np.abs(gray_resized.astype(np.float32) - prev_face_gray.astype(np.float32)) / 255.0
        landmark_drift = float(np.clip(np.mean(flow_diff) * 2.8, 0.0, 1.0))

    notes_parts = []
    if color_mismatch_score > 0.42:
        notes_parts.append("Elevated Lab color-channel shift against surrounding frame region.")
    if sharpness_ratio > 1.9 or sharpness_ratio < 0.48:
        notes_parts.append(f"Face/background sharpness ratio ({sharpness_ratio:.2f}x) suggests potential resampling mismatch.")
    if symmetry_score < 0.62:
        notes_parts.append("Asymmetric facial illumination or bilateral shading gradient detected.")
    if blink_anomaly_flag:
        notes_parts.append("Low upper-eye contrast variance flagged for manual blink inspection.")
    if landmark_drift > 0.40:
        notes_parts.append("Elevated frame-to-frame facial texture drift across video samples.")
    if not notes_parts:
        notes_parts.append("Facial geometry and local texture metrics are within typical photographic variance.")

    return {
        "symmetry_score": round(symmetry_score, 4),
        "sharpness_ratio": round(sharpness_ratio, 4),
        "color_mismatch_score": round(color_mismatch_score, 4),
        "blink_anomaly_flag": blink_anomaly_flag,
        "lip_sync_variance": round(lip_sync_variance, 4),
        "landmark_drift": round(landmark_drift, 4),
        "texture_anomaly": round(texture_anomaly, 4),
        "notes": " ".join(notes_parts),
        "gray_resized": gray_resized,
    }
