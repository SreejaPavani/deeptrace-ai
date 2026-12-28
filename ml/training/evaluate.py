"""Evaluate probabilistic calibration (ECE, Brier score, ROC-AUC)."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import brier_score_loss, roc_auc_score


def expected_calibration_error(probs: np.ndarray, labels: np.ndarray, bins: int = 10) -> float:
    edges = np.linspace(0.0, 1.0, bins + 1)
    ece = 0.0
    n = len(probs)
    for lo, hi in zip(edges[:-1], edges[1:]):
        mask = (probs >= lo) & (probs < hi if hi < 1.0 else probs <= hi)
        if np.any(mask):
            ece += (np.sum(mask) / n) * abs(float(np.mean(probs[mask]) - np.mean(labels[mask])))
    return round(float(ece), 4)


def evaluate_predictions(probs: np.ndarray, labels: np.ndarray) -> dict[str, float]:
    return {
        "roc_auc": round(float(roc_auc_score(labels, probs)), 4),
        "brier_score": round(float(brier_score_loss(labels, probs)), 4),
        "ece": expected_calibration_error(probs, labels),
    }


if __name__ == "__main__":
    p = np.array([0.12, 0.28, 0.55, 0.72, 0.89, 0.18, 0.66, 0.81])
    y = np.array([0, 0, 1, 1, 1, 0, 1, 1])
    print(evaluate_predictions(p, y))
