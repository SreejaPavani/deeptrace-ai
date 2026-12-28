from __future__ import annotations

import cv2
import numpy as np


def compute_frequency_spectrum(rgb: np.ndarray) -> tuple[float, np.ndarray, dict]:
    """Compute 2D FFT log-magnitude spectrum and radial high-frequency anomaly score."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    h, w = gray.shape
    # Apply Hann window to eliminate boundary spectral leakage
    win = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)
    f = np.fft.fftshift(np.fft.fft2((gray - gray.mean()) * win))
    mag = np.log1p(np.abs(f))
    mag_norm = (mag - mag.min()) / (mag.max() - mag.min() + 1e-6)

    # Compute radial profile energy ratio (high frequency vs mid frequency)
    cy, cx = h // 2, w // 2
    yy, xx = np.ogrid[:h, :w]
    rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    max_r = max(min(cy, cx), 1)
    mid_mask = (rr >= max_r * 0.20) & (rr < max_r * 0.55)
    high_mask = (rr >= max_r * 0.55) & (rr < max_r * 0.95)
    mid_e = float(np.mean(mag_norm[mid_mask])) if np.any(mid_mask) else 0.5
    high_e = float(np.mean(mag_norm[high_mask])) if np.any(high_mask) else 0.3
    hf_ratio = float(high_e / (mid_e + 1e-5))

    # Periodic peakiness proxy (upsampling checkerboard artifacts produce sharp off-center peaks)
    high_vals = mag_norm[high_mask]
    peak_gap = float(np.percentile(high_vals, 99.5) - np.median(high_vals)) if high_vals.size > 0 else 0.0

    score = float(np.clip(0.50 * min(abs(hf_ratio - 0.72) / 0.55, 1.0) + 0.50 * min(peak_gap / 0.36, 1.0), 0.05, 0.93))

    fft_rgb = cv2.cvtColor(
        cv2.applyColorMap(np.clip(mag_norm * 255.0, 0, 255).astype(np.uint8), cv2.COLORMAP_VIRIDIS),
        cv2.COLOR_BGR2RGB,
    )
    return round(score, 4), fft_rgb, {
        "mid_band_energy": round(mid_e, 4),
        "high_band_energy": round(high_e, 4),
        "high_to_mid_ratio": round(hf_ratio, 4),
        "spectral_peak_gap": round(peak_gap, 4),
    }
