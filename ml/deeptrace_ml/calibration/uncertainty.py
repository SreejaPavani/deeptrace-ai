from __future__ import annotations

import numpy as np


def bootstrap_interval(scores: list[float], confidence: float = 0.95, n_resamples: int = 300) -> tuple[float, float]:
    """Non-parametric bootstrap interval across per-frame or per-model scores."""
    if len(scores) < 2:
        val = float(scores[0]) if scores else 0.5
        return (round(max(0.01, val - 0.08), 4), round(min(0.99, val + 0.08), 4))
    arr = np.asarray(scores, dtype=np.float32)
    rng = np.random.default_rng(42)
    means = rng.choice(arr, size=(n_resamples, len(arr)), replace=True).mean(axis=1)
    alpha = (1.0 - confidence) / 2.0
    low, high = np.quantile(means, [alpha, 1.0 - alpha])
    return (round(float(np.clip(low, 0.01, 0.98)), 4), round(float(np.clip(high, 0.02, 0.99)), 4))
