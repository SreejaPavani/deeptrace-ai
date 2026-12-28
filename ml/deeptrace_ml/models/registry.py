from __future__ import annotations

from pathlib import Path
from typing import Any

import torch


def resolve_device(requested: str = "auto") -> torch.device:
    if requested == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    if requested == "cpu":
        return torch.device("cpu")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


class ModelRegistry:
    """Tracks active model versions and optional fine-tuned checkpoint paths."""

    def __init__(self, weights_dir: str | Path | None = None) -> None:
        default_dir = Path(__file__).resolve().parents[2] / "weights"
        self.weights_dir = Path(weights_dir) if weights_dir else default_dir

    def checkpoint_path(self, filename: str) -> Path | None:
        candidate = self.weights_dir / filename
        return candidate if candidate.exists() and candidate.is_file() else None

    def list_models(self) -> list[dict[str, Any]]:
        cnn_ckpt = self.checkpoint_path("efficientnet_b4_forensics.pt")
        vit_ckpt = self.checkpoint_path("vit_b16_forensics.pt")
        return [
            {
                "id": "cnn-spatial-v1",
                "name": "DeepTrace Spatial CNN",
                "architecture": "PyTorch Multi-Branch Residual SRM-CNN (EfficientNet-B4 checkpoint compatible)",
                "version": "1.0.0",
                "status": "active",
                "runtime_mode": "pretrained_checkpoint" if cnn_ckpt else "signal_calibrated_baseline",
                "checkpoint_found": bool(cnn_ckpt),
                "default_weight": 0.32,
                "modalities": ["image", "video"],
                "known_limitations": [
                    "Sensitive to aggressive JPEG/H.264 recompression.",
                    "Portrait beauty filters and heavy denoising can elevate residual anomaly scores.",
                ],
            },
            {
                "id": "vit-global-v1",
                "name": "DeepTrace Vision Transformer",
                "architecture": "PyTorch Patch Self-Attention Encoder (ViT-B/16 checkpoint compatible)",
                "version": "1.0.0",
                "status": "active",
                "runtime_mode": "pretrained_checkpoint" if vit_ckpt else "signal_calibrated_baseline",
                "checkpoint_found": bool(vit_ckpt),
                "default_weight": 0.28,
                "modalities": ["image", "video"],
                "known_limitations": [
                    "Tight face crops with little background context reduce global coherence signal.",
                    "Studio multi-point lighting may trigger elevated patch divergence.",
                ],
            },
            {
                "id": "temporal-analyzer-v1",
                "name": "Temporal Consistency Analyzer",
                "architecture": "OpenCV Optical/Intensity Drift & Landmark Stability Estimator",
                "version": "1.0.0",
                "status": "active",
                "runtime_mode": "deterministic_cv_forensics",
                "checkpoint_found": True,
                "default_weight": 0.20,
                "modalities": ["video"],
                "known_limitations": [
                    "Rapid camera panning or strobe lighting increases frame-to-frame difference.",
                ],
            },
            {
                "id": "spectral-ela-v1",
                "name": "Frequency & ELA Signal Suite",
                "architecture": "2D FFT Radial Spectrum + Error Level Analysis (OpenCV)",
                "version": "1.0.0",
                "status": "active",
                "runtime_mode": "deterministic_cv_forensics",
                "checkpoint_found": True,
                "default_weight": 0.20,
                "modalities": ["image", "video"],
                "known_limitations": [
                    "Multiple re-saves flatten ELA differentials and weaken compression mismatch cues.",
                ],
            },
        ]
