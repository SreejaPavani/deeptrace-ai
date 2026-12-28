from __future__ import annotations

import cv2
import numpy as np


def assess_media_quality(rgb: np.ndarray, file_size_bytes: int | None = None, is_video: bool = False) -> tuple[list[str], dict]:
    """Detect quality factors that reduce forensic detector reliability."""
    h, w = rgb.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    blur_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    # Blockiness proxy for JPEG/H.264 recompression (8x8 boundary jumps)
    dx = np.abs(np.diff(gray.astype(np.float32), axis=1))
    dy = np.abs(np.diff(gray.astype(np.float32), axis=0))
    block_x = float(np.mean(dx[:, 7::8])) if dx.shape[1] > 16 else 0.0
    non_block_x = float(np.mean(dx)) + 1e-5
    blockiness_ratio = float(block_x / non_block_x)

    warnings: list[str] = []
    if min(w, h) < 360:
        warnings.append("low_resolution_media")
    if blur_var < 55.0:
        warnings.append("motion_or_defocus_blur_detected")
    if brightness < 42.0:
        warnings.append("low_light_conditions")
    if brightness > 220.0:
        warnings.append("overexposed_highlights")
    if blockiness_ratio > 1.18:
        warnings.append("high_recompression_detected")
    if file_size_bytes is not None and not is_video:
        bpp = (file_size_bytes * 8.0) / max(w * h, 1)
        if bpp < 0.75 and "high_recompression_detected" not in warnings:
            warnings.append("high_recompression_detected")

    metrics = {
        "blur_variance": round(blur_var, 2),
        "mean_brightness": round(brightness, 2),
        "contrast_std": round(contrast, 2),
        "blockiness_ratio": round(blockiness_ratio, 3),
    }
    return warnings, metrics
