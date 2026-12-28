from __future__ import annotations

import numpy as np


def temperature_scale_logits(logits: np.ndarray, temperature: float = 1.12) -> np.ndarray:
    """Scale raw logits by temperature T > 0 to reduce overconfident predictions."""
    t = max(float(temperature), 0.1)
    scaled = np.clip(logits / t, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-scaled))
