from __future__ import annotations

import time
from pathlib import Path
from typing import Callable

import numpy as np
import yaml

from .calibration.uncertainty import bootstrap_interval
from .explainability.attention_rollout import render_attention_overlay
from .explainability.ela import compute_ela
from .explainability.frequency import compute_frequency_spectrum
from .explainability.gradcam import render_heatmap_overlay
from .explainability.region_extractor import extract_suspicious_regions
from .models.cnn_detector import CNNSpatialDetector
from .models.ensemble import fuse_model_scores
from .models.registry import ModelRegistry, resolve_device
from .models.temporal_analyzer import analyze_temporal_consistency
from .models.vit_detector import ViTGlobalDetector
from .preprocessing.face_detector import detect_faces
from .preprocessing.image_loader import load_image_rgb, save_rgb
from .preprocessing.landmark_tracker import analyze_face_geometry_and_texture
from .preprocessing.quality_checks import assess_media_quality
from .preprocessing.video_sampler import sample_video_frames
from .reporting.evidence_builder import STANDARD_DISCLAIMER, STANDARD_LIMITATIONS, build_evidence_summary
from .schemas import AnalysisOutput


ProgressCallback = Callable[[str, int, str], None]


class ForensicsPipeline:
    """Orchestrates image & video forensic analysis using PyTorch + OpenCV."""

    def __init__(self, weights_dir: str | Path | None = None, device: str = "auto") -> None:
        self.device = resolve_device(device)
        self.registry = ModelRegistry(weights_dir=weights_dir)
        self.cnn = CNNSpatialDetector(
            device=self.device,
            checkpoint_path=self.registry.checkpoint_path("efficientnet_b4_forensics.pt"),
        )
        self.vit = ViTGlobalDetector(
            device=self.device,
            checkpoint_path=self.registry.checkpoint_path("vit_b16_forensics.pt"),
        )
        cfg_path = Path(__file__).resolve().parents[1] / "configs" / "ensemble.yaml"
        if cfg_path.exists():
            self.ensemble_cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        else:
            self.ensemble_cfg = {}

    def _emit(self, cb: ProgressCallback | None, stage: str, pct: int, message: str) -> None:
        if cb is not None:
            cb(stage, pct, message)

    def _check_c2pa_hint(self, file_path: Path) -> bool:
        try:
            with file_path.open("rb") as fh:
                chunk = fh.read(1024 * 1024)
            return b"c2pa" in chunk.lower() or b"jumb" in chunk.lower()
        except Exception:
            return False

    def analyze_image(
        self,
        image_path: str | Path,
        output_dir: str | Path,
        progress_cb: ProgressCallback | None = None,
        model_profile: str = "balanced",
    ) -> AnalysisOutput:
        t0 = time.perf_counter()
        img_path = Path(image_path)
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        self._emit(progress_cb, "ingested", 15, "Decoding image and inspecting container metadata...")
        rgb, file_meta = load_image_rgb(img_path, max_dimension=1280)
        warnings, quality_metrics = assess_media_quality(rgb, file_meta.get("file_size_bytes"), is_video=False)
        c2pa_found = self._check_c2pa_hint(img_path)

        self._emit(progress_cb, "faces_detected", 30, "Detecting faces and facial texture inconsistencies...")
        face_entries = detect_faces(rgb)

        self._emit(progress_cb, "cnn_done", 52, "Running PyTorch spatial residual CNN analysis...")
        cnn_score, cnn_map, cnn_details = self.cnn.predict(rgb)

        self._emit(progress_cb, "vit_done", 70, "Running PyTorch Vision Transformer patch analysis...")
        vit_score, vit_map, vit_details = self.vit.predict(rgb)

        ela_score, ela_map, ela_rgb, ela_details = compute_ela(rgb, quality=90)
        freq_score, fft_rgb, freq_details = compute_frequency_spectrum(rgb)

        self._emit(progress_cb, "heatmaps_ready", 86, "Generating Grad-CAM, attention, ELA, and FFT overlays...")
        fused_map = np.clip(0.45 * cnn_map + 0.35 * vit_map + 0.20 * ela_map, 0.0, 1.0)
        original_file = save_rgb(rgb, out_dir / "original.png")
        gradcam_file = save_rgb(render_heatmap_overlay(rgb, cnn_map, alpha=0.50), out_dir / "gradcam_overlay.png")
        attention_file = save_rgb(render_attention_overlay(rgb, vit_map, alpha=0.50), out_dir / "attention_overlay.png")
        fused_file = save_rgb(render_heatmap_overlay(rgb, fused_map, alpha=0.52), out_dir / "fused_overlay.png")
        ela_file = save_rgb(ela_rgb, out_dir / "ela_map.png")
        fft_file = save_rgb(fft_rgb, out_dir / "fft_spectrum.png")

        regions = extract_suspicious_regions(cnn_map, vit_map, ela_map, threshold=0.55, max_regions=8)

        faces_out: list[dict] = []
        for entry in face_entries:
            metrics = analyze_face_geometry_and_texture(rgb, entry)
            x0, y0, bw, bh = entry["px_box"]
            local_score = float(np.clip(
                0.35 * float(cnn_map[y0 : y0 + bh, x0 : x0 + bw].mean())
                + 0.25 * float(vit_map[y0 : y0 + bh, x0 : x0 + bw].mean())
                + 0.22 * metrics["color_mismatch_score"]
                + 0.18 * metrics["texture_anomaly"],
                0.05,
                0.96,
            ))
            crop_name = f"face_{entry['face_index']}.png"
            save_rgb(entry["crop"], out_dir / crop_name)
            nb = entry["norm_box"]
            faces_out.append({
                "face_index": entry["face_index"],
                "x": nb["x"],
                "y": nb["y"],
                "width": nb["width"],
                "height": nb["height"],
                "manipulation_score": round(local_score, 4),
                "symmetry_score": metrics["symmetry_score"],
                "sharpness_ratio": metrics["sharpness_ratio"],
                "color_mismatch_score": metrics["color_mismatch_score"],
                "blink_anomaly_flag": metrics["blink_anomaly_flag"],
                "lip_sync_variance": metrics["lip_sync_variance"],
                "landmark_drift": metrics["landmark_drift"],
                "crop_filename": crop_name,
                "notes": metrics["notes"],
            })
            if min(bw, bh) < 72 and "low_resolution_face_crop" not in warnings:
                warnings.append("low_resolution_face_crop")

        weights = self.ensemble_cfg.get("weights", {}).get("image", {
            "cnn_spatial": 0.40,
            "vit_global": 0.35,
            "frequency_spectral": 0.13,
            "ela_compression": 0.12,
        })
        if model_profile == "strict":
            weights = {**weights, "cnn_spatial": 0.43, "vit_global": 0.37, "frequency_spectral": 0.10, "ela_compression": 0.10}
        temp = float(self.ensemble_cfg.get("calibration", {}).get("temperature", 1.12))

        model_scores = {
            "cnn_spatial": cnn_score,
            "vit_global": vit_score,
            "frequency_spectral": freq_score,
            "ela_compression": ela_score,
        }
        ensemble = fuse_model_scores(model_scores, weights, temperature=temp, quality_warnings=warnings)

        model_breakdown = {
            "cnn_spatial": {
                "model": self.cnn.model_name,
                "display_name": "Spatial Residual CNN",
                "score": cnn_score,
                "weight": weights["cnn_spatial"],
                "runtime_mode": self.cnn.runtime_mode,
                "calibration_note": "High-pass SRM residuals paired with localized noise-floor CV and chroma correlation.",
                "details": cnn_details,
            },
            "vit_global": {
                "model": self.vit.model_name,
                "display_name": "Vision Transformer (Patch Attention)",
                "score": vit_score,
                "weight": weights["vit_global"],
                "runtime_mode": self.vit.runtime_mode,
                "calibration_note": "12x12 patch self-attention coherence and global descriptor outlier gap.",
                "details": vit_details,
            },
            "frequency_spectral": {
                "model": "fft_radial_v1",
                "display_name": "2D FFT Spectral Analyzer",
                "score": freq_score,
                "weight": weights["frequency_spectral"],
                "runtime_mode": "deterministic_cv_forensics",
                "calibration_note": "Radial high-to-mid band energy ratio and off-center periodic peakiness.",
                "details": freq_details,
            },
            "ela_compression": {
                "model": "ela_jpeg_v1",
                "display_name": "Error Level Analysis (ELA)",
                "score": ela_score,
                "weight": weights["ela_compression"],
                "runtime_mode": "deterministic_cv_forensics",
                "calibration_note": "Recompression differential variance at JPEG Q=90.",
                "details": ela_details,
            },
        }

        metadata_signals = {
            **file_meta,
            "quality_metrics": quality_metrics,
            "c2pa_credentials_detected": c2pa_found,
            "c2pa_status": "signature_markers_present" if c2pa_found else "not_found",
            "limitations": STANDARD_LIMITATIONS,
            "summary_narrative": build_evidence_summary(
                ensemble["likelihood_band"], ensemble["model_disagreement"], warnings
            ),
            "device": str(self.device),
            "model_profile": model_profile,
        }

        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        self._emit(progress_cb, "completed", 100, "Probabilistic forensic analysis complete.")

        return AnalysisOutput(
            media_type="image",
            manipulation_likelihood=ensemble["manipulation_likelihood"],
            confidence_interval_95=ensemble["confidence_interval_95"],
            likelihood_band=ensemble["likelihood_band"],
            model_disagreement=ensemble["model_disagreement"],
            disagreement_index=ensemble["disagreement_index"],
            media_quality_warnings=warnings,
            disclaimer=STANDARD_DISCLAIMER,
            model_breakdown=model_breakdown,
            regions=regions,
            faces=faces_out,
            timeline=[],
            metadata_signals=metadata_signals,
            artifact_files={
                "original": Path(original_file).name,
                "gradcam_overlay": Path(gradcam_file).name,
                "attention_overlay": Path(attention_file).name,
                "fused_overlay": Path(fused_file).name,
                "ela_map": Path(ela_file).name,
                "fft_spectrum": Path(fft_file).name,
            },
            processing_ms=elapsed_ms,
            runtime_mode=self.cnn.runtime_mode,
        )

    def analyze_video(
        self,
        video_path: str | Path,
        output_dir: str | Path,
        progress_cb: ProgressCallback | None = None,
        model_profile: str = "balanced",
        max_frames: int = 20,
    ) -> AnalysisOutput:
        t0 = time.perf_counter()
        vid_path = Path(video_path)
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        self._emit(progress_cb, "ingested", 12, "Sampling video keyframes and reading stream metadata...")
        sampled, vid_meta = sample_video_frames(vid_path, max_frames=max_frames, max_dimension=960)
        c2pa_found = self._check_c2pa_hint(vid_path)
        warnings, quality_metrics = assess_media_quality(sampled[0][2], vid_meta.get("file_size_bytes"), is_video=True)

        self._emit(progress_cb, "faces_detected", 28, "Analyzing inter-frame temporal consistency...")
        temp_score, diffs, temp_details = analyze_temporal_consistency(sampled)

        cnn_scores: list[float] = []
        vit_scores: list[float] = []
        timeline: list[dict] = []
        peak_idx = 0
        peak_score = -1.0
        peak_data: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None = None
        prev_face_gray: np.ndarray | None = None
        best_faces: list[dict] = []

        self._emit(progress_cb, "cnn_done", 48, "Running CNN & ViT inference across sampled video frames...")
        for i, (f_idx, ts, rgb) in enumerate(sampled):
            c_score, c_map, _ = self.cnn.predict(rgb)
            v_score, v_map, _ = self.vit.predict(rgb)
            e_score, e_map, e_rgb = compute_ela(rgb, quality=88)[:3]
            frame_raw = float(np.clip(0.42 * c_score + 0.34 * v_score + 0.24 * min(diffs[i] * 3.0, 1.0), 0.05, 0.96))

            cnn_scores.append(c_score)
            vit_scores.append(v_score)
            timeline.append({
                "frame_index": f_idx,
                "timestamp_sec": ts,
                "score": round(frame_raw, 4),
                "smoothed_score": round(frame_raw, 4),
                "cnn_score": c_score,
                "vit_score": v_score,
                "temporal_diff": diffs[i],
                "flagged": frame_raw >= 0.60,
            })

            if frame_raw > peak_score:
                peak_score = frame_raw
                peak_idx = i
                peak_data = (rgb, c_map, v_map, e_map)

            if i in (0, len(sampled) // 2, len(sampled) - 1):
                faces = detect_faces(rgb)
                if faces:
                    f0 = faces[0]
                    fm = analyze_face_geometry_and_texture(rgb, f0, prev_face_gray=prev_face_gray)
                    prev_face_gray = fm["gray_resized"]
                    best_faces = faces[:3]

            pct = 48 + int((i + 1) / max(len(sampled), 1) * 32)
            if i == len(sampled) // 2:
                self._emit(progress_cb, "vit_done", pct, f"Evaluated frame {i + 1}/{len(sampled)}...")

        # 3-point moving average smoothing on video timeline
        for i in range(len(timeline)):
            lo = max(0, i - 1)
            hi = min(len(timeline), i + 2)
            avg = float(np.mean([t["score"] for t in timeline[lo:hi]]))
            timeline[i]["smoothed_score"] = round(avg, 4)

        self._emit(progress_cb, "heatmaps_ready", 88, "Rendering forensic overlays for highest-anomaly keyframe...")
        assert peak_data is not None
        peak_rgb, peak_cnn_map, peak_vit_map, peak_ela_map = peak_data
        peak_ela_score, _, peak_ela_rgb, ela_details = compute_ela(peak_rgb, quality=88)
        freq_score, fft_rgb, freq_details = compute_frequency_spectrum(peak_rgb)

        fused_map = np.clip(0.45 * peak_cnn_map + 0.35 * peak_vit_map + 0.20 * peak_ela_map, 0.0, 1.0)
        original_file = save_rgb(peak_rgb, out_dir / "original.png")
        gradcam_file = save_rgb(render_heatmap_overlay(peak_rgb, peak_cnn_map, alpha=0.50), out_dir / "gradcam_overlay.png")
        attention_file = save_rgb(render_attention_overlay(peak_rgb, peak_vit_map, alpha=0.50), out_dir / "attention_overlay.png")
        fused_file = save_rgb(render_heatmap_overlay(peak_rgb, fused_map, alpha=0.52), out_dir / "fused_overlay.png")
        ela_file = save_rgb(peak_ela_rgb, out_dir / "ela_map.png")
        fft_file = save_rgb(fft_rgb, out_dir / "fft_spectrum.png")

        peak_frame_meta = timeline[peak_idx]
        regions = extract_suspicious_regions(
            peak_cnn_map,
            peak_vit_map,
            peak_ela_map,
            threshold=0.54,
            max_regions=10,
            frame_index=peak_frame_meta["frame_index"],
            timestamp_sec=peak_frame_meta["timestamp_sec"],
        )

        faces_out: list[dict] = []
        for entry in (best_faces or detect_faces(peak_rgb)):
            fm = analyze_face_geometry_and_texture(peak_rgb, entry, prev_face_gray=prev_face_gray)
            x0, y0, bw, bh = entry["px_box"]
            ph, pw = peak_cnn_map.shape[:2]
            cx0, cy0 = min(x0, pw - 1), min(y0, ph - 1)
            cx1, cy1 = min(x0 + bw, pw), min(y0 + bh, ph)
            local_score = float(np.clip(
                0.38 * float(peak_cnn_map[cy0:cy1, cx0:cx1].mean())
                + 0.25 * float(peak_vit_map[cy0:cy1, cx0:cx1].mean())
                + 0.20 * fm["color_mismatch_score"]
                + 0.17 * fm["landmark_drift"],
                0.05,
                0.96,
            ))
            crop_name = f"face_{entry['face_index']}.png"
            save_rgb(entry["crop"], out_dir / crop_name)
            nb = entry["norm_box"]
            faces_out.append({
                "face_index": entry["face_index"],
                "x": nb["x"],
                "y": nb["y"],
                "width": nb["width"],
                "height": nb["height"],
                "manipulation_score": round(local_score, 4),
                "symmetry_score": fm["symmetry_score"],
                "sharpness_ratio": fm["sharpness_ratio"],
                "color_mismatch_score": fm["color_mismatch_score"],
                "blink_anomaly_flag": fm["blink_anomaly_flag"],
                "lip_sync_variance": fm["lip_sync_variance"],
                "landmark_drift": fm["landmark_drift"],
                "crop_filename": crop_name,
                "notes": fm["notes"],
            })

        mean_cnn = round(float(np.mean(cnn_scores)), 4)
        mean_vit = round(float(np.mean(vit_scores)), 4)
        weights = self.ensemble_cfg.get("weights", {}).get("video", {
            "cnn_spatial": 0.32,
            "vit_global": 0.28,
            "temporal_consistency": 0.20,
            "frequency_spectral": 0.10,
            "ela_compression": 0.10,
        })
        temp = float(self.ensemble_cfg.get("calibration", {}).get("temperature", 1.12))
        model_scores = {
            "cnn_spatial": mean_cnn,
            "vit_global": mean_vit,
            "temporal_consistency": temp_score,
            "frequency_spectral": freq_score,
            "ela_compression": peak_ela_score,
        }
        ensemble = fuse_model_scores(model_scores, weights, temperature=temp, quality_warnings=warnings)
        boot_low, boot_high = bootstrap_interval([t["score"] for t in timeline])
        # Blend analytical CI with frame-bootstrap interval
        ci_low = round(min(ensemble["confidence_interval_95"][0], boot_low), 4)
        ci_high = round(max(ensemble["confidence_interval_95"][1], boot_high), 4)

        model_breakdown = {
            "cnn_spatial": {
                "model": self.cnn.model_name,
                "display_name": "Spatial Residual CNN",
                "score": mean_cnn,
                "weight": weights["cnn_spatial"],
                "runtime_mode": self.cnn.runtime_mode,
                "calibration_note": "Mean spatial residual anomaly across sampled keyframes.",
                "details": {"sampled_frames": len(sampled), "peak_frame_score": round(max(cnn_scores), 4)},
            },
            "vit_global": {
                "model": self.vit.model_name,
                "display_name": "Vision Transformer (Patch Attention)",
                "score": mean_vit,
                "weight": weights["vit_global"],
                "runtime_mode": self.vit.runtime_mode,
                "calibration_note": "Mean patch self-attention coherence across sampled keyframes.",
                "details": {"sampled_frames": len(sampled), "peak_frame_score": round(max(vit_scores), 4)},
            },
            "temporal_consistency": {
                "model": "temporal_diff_v1",
                "display_name": "Temporal Consistency Analyzer",
                "score": temp_score,
                "weight": weights["temporal_consistency"],
                "runtime_mode": "deterministic_cv_forensics",
                "calibration_note": "Inter-frame luminance jitter, spike ratio, and histogram drift.",
                "details": temp_details,
            },
            "frequency_spectral": {
                "model": "fft_radial_v1",
                "display_name": "2D FFT Spectral Analyzer",
                "score": freq_score,
                "weight": weights["frequency_spectral"],
                "runtime_mode": "deterministic_cv_forensics",
                "calibration_note": "Evaluated on highest-anomaly keyframe.",
                "details": freq_details,
            },
            "ela_compression": {
                "model": "ela_jpeg_v1",
                "display_name": "Error Level Analysis (ELA)",
                "score": peak_ela_score,
                "weight": weights["ela_compression"],
                "runtime_mode": "deterministic_cv_forensics",
                "calibration_note": "Evaluated on highest-anomaly keyframe.",
                "details": ela_details,
            },
        }

        metadata_signals = {
            **vid_meta,
            "quality_metrics": quality_metrics,
            "peak_keyframe_index": peak_frame_meta["frame_index"],
            "peak_keyframe_timestamp_sec": peak_frame_meta["timestamp_sec"],
            "c2pa_credentials_detected": c2pa_found,
            "c2pa_status": "signature_markers_present" if c2pa_found else "not_found",
            "limitations": STANDARD_LIMITATIONS,
            "summary_narrative": build_evidence_summary(
                ensemble["likelihood_band"], ensemble["model_disagreement"], warnings
            ),
            "device": str(self.device),
            "model_profile": model_profile,
        }

        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        self._emit(progress_cb, "completed", 100, "Video probabilistic forensic analysis complete.")

        return AnalysisOutput(
            media_type="video",
            manipulation_likelihood=ensemble["manipulation_likelihood"],
            confidence_interval_95=[ci_low, ci_high],
            likelihood_band=ensemble["likelihood_band"],
            model_disagreement=ensemble["model_disagreement"],
            disagreement_index=ensemble["disagreement_index"],
            media_quality_warnings=warnings,
            disclaimer=STANDARD_DISCLAIMER,
            model_breakdown=model_breakdown,
            regions=regions,
            faces=faces_out,
            timeline=timeline,
            metadata_signals=metadata_signals,
            artifact_files={
                "original": Path(original_file).name,
                "gradcam_overlay": Path(gradcam_file).name,
                "attention_overlay": Path(attention_file).name,
                "fused_overlay": Path(fused_file).name,
                "ela_map": Path(ela_file).name,
                "fft_spectrum": Path(fft_file).name,
            },
            processing_ms=elapsed_ms,
            runtime_mode=self.cnn.runtime_mode,
        )


_PIPELINE_SINGLETON: ForensicsPipeline | None = None


def get_pipeline() -> ForensicsPipeline:
    global _PIPELINE_SINGLETON
    if _PIPELINE_SINGLETON is None:
        _PIPELINE_SINGLETON = ForensicsPipeline()
    return _PIPELINE_SINGLETON


def run_analysis(
    file_path: str | Path,
    media_type: str,
    output_dir: str | Path,
    progress_cb: ProgressCallback | None = None,
    model_profile: str = "balanced",
) -> AnalysisOutput:
    pipeline = get_pipeline()
    if media_type == "video":
        return pipeline.analyze_video(file_path, output_dir, progress_cb=progress_cb, model_profile=model_profile)
    return pipeline.analyze_image(file_path, output_dir, progress_cb=progress_cb, model_profile=model_profile)
