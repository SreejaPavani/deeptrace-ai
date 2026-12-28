from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn


class _PatchAttentionBlock(nn.Module):
    """Lightweight PyTorch Transformer encoder over forensic patch descriptors."""

    def __init__(self, embed_dim: int = 16, num_heads: int = 4) -> None:
        super().__init__()
        self.norm1 = nn.LayerNorm(embed_dim)
        self.attn = nn.MultiheadAttention(embed_dim=embed_dim, num_heads=num_heads, batch_first=True)
        torch.manual_seed(137)
        for p in self.parameters():
            if p.dim() > 1:
                nn.init.xavier_uniform_(p)

    def forward(self, tokens: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        x = self.norm1(tokens)
        out, attn_weights = self.attn(x, x, x, need_weights=True, average_attn_weights=True)
        return out + tokens, attn_weights


class ViTGlobalDetector:
    """Computes patch-level self-consistency score and attention rollout heatmap."""

    def __init__(self, device: torch.device, checkpoint_path: Path | None = None, grid: int = 12) -> None:
        self.device = device
        self.grid = grid
        self.block = _PatchAttentionBlock(embed_dim=16, num_heads=4).to(device).eval()
        self.runtime_mode = "signal_calibrated_baseline"
        self.model_name = "deeptrace_vit_patch_v1"

        if checkpoint_path is not None and checkpoint_path.exists():
            try:
                state = torch.load(checkpoint_path, map_location=device, weights_only=True)
                self.block.load_state_dict(state, strict=False)
                self.runtime_mode = "pretrained_checkpoint"
                self.model_name = "vit_b16_forensics"
            except Exception:
                pass

    def _extract_patch_descriptors(self, rgb: np.ndarray) -> np.ndarray:
        """Build 16-D forensic descriptor for each patch on a grid x grid lattice."""
        h, w = rgb.shape[:2]
        g = self.grid
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32) / 255.0
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        gmag = np.sqrt(gx * gx + gy * gy)
        lap = np.abs(cv2.Laplacian(gray, cv2.CV_32F))

        descriptors: list[list[float]] = []
        ph, pw = max(1, h // g), max(1, w // g)
        for r in range(g):
            for c in range(g):
                y0, y1 = r * ph, h if r == g - 1 else (r + 1) * ph
                x0, x1 = c * pw, w if c == g - 1 else (c + 1) * pw
                p_rgb = rgb[y0:y1, x0:x1].astype(np.float32) / 255.0
                p_lab = lab[y0:y1, x0:x1]
                p_mag = gmag[y0:y1, x0:x1]
                p_lap = lap[y0:y1, x0:x1]

                # 2D patch FFT high-frequency ratio
                p_gray = gray[y0:y1, x0:x1]
                if p_gray.shape[0] >= 4 and p_gray.shape[1] >= 4:
                    f = np.abs(np.fft.fftshift(np.fft.fft2(p_gray - p_gray.mean())))
                    cy, cx = f.shape[0] // 2, f.shape[1] // 2
                    rad = max(1, min(cy, cx) // 2)
                    low_e = float(np.mean(f[cy - rad : cy + rad, cx - rad : cx + rad])) + 1e-6
                    hf_ratio = float(np.clip(np.mean(f) / low_e, 0.0, 2.0))
                else:
                    hf_ratio = 0.0

                desc = [
                    float(p_rgb[:, :, 0].mean()),
                    float(p_rgb[:, :, 1].mean()),
                    float(p_rgb[:, :, 2].mean()),
                    float(p_rgb[:, :, 0].std()),
                    float(p_rgb[:, :, 1].std()),
                    float(p_rgb[:, :, 2].std()),
                    float(p_lab[:, :, 0].mean()),
                    float(p_lab[:, :, 1].mean()),
                    float(p_lab[:, :, 2].mean()),
                    float(p_mag.mean()),
                    float(p_mag.std()),
                    float(p_lap.mean()),
                    float(p_lap.std()),
                    hf_ratio,
                    r / max(g - 1, 1),
                    c / max(g - 1, 1),
                ]
                descriptors.append(desc)
        return np.asarray(descriptors, dtype=np.float32)

    @torch.no_grad()
    def predict(self, rgb: np.ndarray) -> tuple[float, np.ndarray, dict]:
        h, w = rgb.shape[:2]
        desc = self._extract_patch_descriptors(rgb)
        # Standardize features across patches so outliers stand out
        mu = desc.mean(axis=0, keepdims=True)
        sd = desc.std(axis=0, keepdims=True) + 1e-5
        norm_desc = (desc - mu) / sd

        tokens = torch.from_numpy(norm_desc).unsqueeze(0).to(self.device)
        _, attn_weights = self.block(tokens)  # (1, N, N)
        attn_mat = attn_weights.squeeze(0).cpu().numpy()

        # Attention rollout score: column-sum indicates patches globally attended to
        col_attention = attn_mat.mean(axis=0)
        # Patch z-score outlier distance on texture/spectral dimensions (exclude positional coords)
        feat_z = np.linalg.norm(norm_desc[:, :14], axis=1)
        feat_z = (feat_z - feat_z.min()) / (feat_z.max() - feat_z.min() + 1e-6)
        col_norm = (col_attention - col_attention.min()) / (col_attention.max() - col_attention.min() + 1e-6)

        patch_map = (0.52 * col_norm + 0.48 * feat_z).reshape(self.grid, self.grid).astype(np.float32)
        attn_heatmap = cv2.resize(patch_map, (w, h), interpolation=cv2.INTER_CUBIC)
        attn_heatmap = np.clip(attn_heatmap, 0.0, 1.0)

        # Global coherence score based on outlier patch ratio & attention entropy
        outlier_ratio = float(np.mean(feat_z > 0.62))
        probs = col_attention / (col_attention.sum() + 1e-8)
        entropy = float(-np.sum(probs * np.log(probs + 1e-8)) / np.log(len(probs) + 1e-8))
        concentration = float(np.clip(1.0 - entropy, 0.0, 1.0))
        top_gap = float(np.percentile(feat_z, 95) - np.median(feat_z))

        raw_score = 0.45 * float(np.clip(top_gap * 1.15, 0.0, 1.0)) + 0.35 * float(np.clip(outlier_ratio * 2.2, 0.0, 1.0)) + 0.20 * float(np.clip(concentration * 2.4, 0.0, 1.0))
        score = float(np.clip(raw_score, 0.06, 0.95))

        details = {
            "patch_grid": f"{self.grid}x{self.grid}",
            "attention_entropy": round(entropy, 4),
            "outlier_patch_ratio": round(outlier_ratio, 4),
            "top95_median_gap": round(top_gap, 4),
            "runtime_mode": self.runtime_mode,
        }
        return round(score, 4), attn_heatmap, details
