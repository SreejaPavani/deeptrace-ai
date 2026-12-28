from __future__ import annotations

import cv2
import numpy as np

from .gradcam import render_heatmap_overlay


def render_attention_overlay(rgb: np.ndarray, attention_map: np.ndarray, alpha: float = 0.50) -> np.ndarray:
    """Render ViT patch attention rollout using the INFERNO colormap."""
    return render_heatmap_overlay(rgb, attention_map, alpha=alpha, colormap=cv2.COLORMAP_INFERNO)
