from __future__ import annotations

import numpy as np


def band_for_score(score: float) -> str:
    if score < 0.25:
        return "low_indicators"
    if score < 0.45:
        return "inconclusive"
    if score < 0.65:
        return "moderate_indicators"
    if score < 0.85:
        return "elevated_indicators"
    return "high_indicators"


def fuse_model_scores(
    model_scores: dict[str, float],
    weights: dict[str, float],
    temperature: float = 1.12,
    quality_warnings: list[str] | None = None,
) -> dict:
    """Weighted probabilistic ensemble fusion with disagreement and 95% confidence interval."""
    quality_warnings = quality_warnings or []
    total_w = sum(weights.get(k, 0.0) for k in model_scores) or 1.0
    raw_prob = sum(model_scores[k] * weights.get(k, 0.0) for k in model_scores) / total_w

    # Apply mild temperature scaling in logit space to avoid overconfident extremes
    clipped = float(np.clip(raw_prob, 1e-4, 1.0 - 1e-4))
    logit = np.log(clipped / (1.0 - clipped))
    calibrated = float(1.0 / (1.0 + np.exp(-(logit / max(temperature, 0.5)))))

    vals = np.asarray(list(model_scores.values()), dtype=np.float32)
    spread = float(np.std(vals))
    disagreement_index = float(np.clip(spread * 2.5, 0.0, 1.0))
    if spread >= 0.20:
        disagreement_label = "high"
    elif spread >= 0.11:
        disagreement_label = "moderate"
    else:
        disagreement_label = "low"

    # Widen confidence interval when models disagree or media quality is degraded
    quality_penalty = 0.035 * len(quality_warnings)
    half_width = float(np.clip(0.055 + spread * 0.9 + quality_penalty, 0.06, 0.24))
    ci_low = round(float(np.clip(calibrated - half_width, 0.01, 0.98)), 4)
    ci_high = round(float(np.clip(calibrated + half_width, 0.02, 0.99)), 4)
    final_prob = round(calibrated, 4)

    return {
        "manipulation_likelihood": final_prob,
        "confidence_interval_95": [ci_low, ci_high],
        "likelihood_band": band_for_score(final_prob),
        "model_disagreement": disagreement_label,
        "disagreement_index": round(disagreement_index, 4),
    }
