"""Fit temperature scaling parameter on validation logits to reduce overconfidence."""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize_scalar


def fit_temperature(logits: np.ndarray, labels: np.ndarray) -> float:
    def nll(temp: float) -> float:
        scaled = np.clip(logits / max(temp, 0.05), -30.0, 30.0)
        probs = 1.0 / (1.0 + np.exp(-scaled))
        probs = np.clip(probs, 1e-6, 1.0 - 1e-6)
        return float(-np.mean(labels * np.log(probs) + (1 - labels) * np.log(1 - probs)))

    res = minimize_scalar(nll, bounds=(0.25, 5.0), method="bounded")
    return round(float(res.x), 4)


if __name__ == "__main__":
    rng = np.random.default_rng(7)
    demo_logits = rng.normal(0.0, 2.5, size=200)
    demo_labels = (demo_logits + rng.normal(0.0, 1.4, size=200) > 0).astype(np.float32)
    print(f"Fitted temperature on synthetic check set: {fit_temperature(demo_logits, demo_labels)}")
