from __future__ import annotations

import cv2
import numpy as np


def analyze_temporal_consistency(frames: list[tuple[int, float, np.ndarray]]) -> tuple[float, list[float], dict]:
    """Measure inter-frame luminance/structural jitter and flicker anomalies."""
    if len(frames) < 2:
        return 0.15, [0.0 for _ in frames], {"pair_count": 0, "mean_diff": 0.0, "spike_ratio": 0.0}

    diffs: list[float] = [0.0]
    hist_drifts: list[float] = []
    prev_gray = cv2.cvtColor(frames[0][2], cv2.COLOR_RGB2GRAY).astype(np.float32)
    prev_hist = cv2.calcHist([prev_gray.astype(np.uint8)], [0], None, [32], [0, 256])
    cv2.normalize(prev_hist, prev_hist)

    for _, _, rgb in frames[1:]:
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
        if gray.shape != prev_gray.shape:
            gray = cv2.resize(gray, (prev_gray.shape[1], prev_gray.shape[0]), interpolation=cv2.INTER_AREA)
        abs_diff = float(np.mean(np.abs(gray - prev_gray)) / 255.0)
        diffs.append(round(abs_diff, 4))

        hist = cv2.calcHist([gray.astype(np.uint8)], [0], None, [32], [0, 256])
        cv2.normalize(hist, hist)
        h_dist = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
        hist_drifts.append(h_dist)
        prev_gray = gray
        prev_hist = hist

    active = np.asarray(diffs[1:], dtype=np.float32)
    med = float(np.median(active)) + 1e-5
    mad = float(np.median(np.abs(active - med))) + 1e-5
    spikes = active > (med + 2.5 * mad + 0.04)
    spike_ratio = float(np.mean(spikes))
    mean_diff = float(np.mean(active))
    jitter_cv = float(np.std(active) / med)
    mean_hist = float(np.mean(hist_drifts)) if hist_drifts else 0.0

    score = float(
        np.clip(
            0.38 * spike_ratio * 2.2
            + 0.32 * min(jitter_cv / 2.0, 1.0)
            + 0.30 * min(mean_hist * 2.0, 1.0),
            0.05,
            0.94,
        )
    )
    return round(score, 4), diffs, {
        "pair_count": len(active),
        "mean_diff": round(mean_diff, 4),
        "jitter_cv": round(jitter_cv, 4),
        "spike_ratio": round(spike_ratio, 4),
        "mean_hist_drift": round(mean_hist, 4),
    }
