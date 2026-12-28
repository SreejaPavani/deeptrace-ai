from __future__ import annotations

import cv2
import numpy as np


def render_heatmap_overlay(
    rgb: np.ndarray,
    heat: np.ndarray,
    alpha: float = 0.48,
    colormap: int = cv2.COLORMAP_TURBO,
) -> np.ndarray:
    """Blend a normalized [0,1] saliency map onto an RGB image using an OpenCV colormap."""
    h, w = rgb.shape[:2]
    heat_resized = cv2.resize(heat.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    heat_u8 = np.clip(heat_resized * 255.0, 0, 255).astype(np.uint8)
    color_bgr = cv2.applyColorMap(heat_u8, colormap)
    color_rgb = cv2.cvtColor(color_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    # Weight opacity by local heatmap intensity so calm areas remain clearly legible
    weight = (alpha * np.clip(heat_resized, 0.15, 1.0))[:, :, None]
    blended = rgb.astype(np.float32) * (1.0 - weight) + color_rgb * weight
    return np.clip(blended, 0, 255).astype(np.uint8)
