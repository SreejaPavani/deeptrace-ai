from __future__ import annotations

from io import BytesIO

import cv2
import numpy as np
from PIL import Image


def compute_ela(rgb: np.ndarray, quality: int = 90) -> tuple[float, np.ndarray, np.ndarray, dict]:
    """Compute Error Level Analysis (ELA) residual map by JPEG re-compression."""
    pil_img = Image.fromarray(rgb)
    buf = BytesIO()
    pil_img.save(buf, format="JPEG", quality=quality)
    buf.seek(0)
    recompressed = np.asarray(Image.open(buf).convert("RGB"), dtype=np.float32)
    diff = np.abs(rgb.astype(np.float32) - recompressed)
    diff_gray = diff.mean(axis=2)

    mean_err = float(np.mean(diff_gray))
    std_err = float(np.std(diff_gray))
    p95 = float(np.percentile(diff_gray, 95))
    cv_ratio = float(std_err / (mean_err + 1e-4))

    # Normalize map for visual forensics display
    scale_max = max(p95 * 1.35, 8.0)
    ela_norm = np.clip(diff_gray / scale_max, 0.0, 1.0).astype(np.float32)
    ela_rgb = np.clip(diff * (255.0 / scale_max), 0, 255).astype(np.uint8)
    # Apply subtle enhancement colormap for easier visual inspection
    ela_heat = cv2.cvtColor(
        cv2.applyColorMap((ela_norm * 255).astype(np.uint8), cv2.COLORMAP_MAGMA),
        cv2.COLOR_BGR2RGB,
    )

    # Higher localized variance ratio indicates potential splicing/inpainting residuals
    score = float(np.clip(0.55 * min(cv_ratio / 2.2, 1.0) + 0.45 * min((p95 - mean_err) / 14.0, 1.0), 0.05, 0.94))
    return round(score, 4), ela_norm, ela_heat if np.mean(ela_rgb) < 40 else ela_rgb, {
        "ela_quality": quality,
        "mean_error": round(mean_err, 3),
        "std_error": round(std_err, 3),
        "p95_error": round(p95, 3),
        "variance_ratio": round(cv_ratio, 3),
    }
