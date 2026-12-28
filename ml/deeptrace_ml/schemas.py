from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class RegionFindingOutput:
    label: str
    artifact_type: str
    x: float
    y: float
    width: float
    height: float
    score: float
    frame_index: int = 0
    timestamp_sec: float = 0.0
    explanation: str = ""


@dataclass
class FaceArtifactOutput:
    face_index: int
    x: float
    y: float
    width: float
    height: float
    manipulation_score: float
    symmetry_score: float
    sharpness_ratio: float
    color_mismatch_score: float
    blink_anomaly_flag: bool
    lip_sync_variance: float
    landmark_drift: float
    crop_filename: str | None = None
    notes: str = ""


@dataclass
class FrameScoreOutput:
    frame_index: int
    timestamp_sec: float
    score: float
    smoothed_score: float
    cnn_score: float
    vit_score: float
    temporal_diff: float
    flagged: bool


@dataclass
class ModelScoreOutput:
    model: str
    display_name: str
    score: float
    weight: float
    runtime_mode: str
    calibration_note: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class AnalysisOutput:
    media_type: str
    manipulation_likelihood: float
    confidence_interval_95: list[float]
    likelihood_band: str
    model_disagreement: str
    disagreement_index: float
    media_quality_warnings: list[str]
    disclaimer: str
    model_breakdown: dict[str, dict[str, Any]]
    regions: list[dict[str, Any]]
    faces: list[dict[str, Any]]
    timeline: list[dict[str, Any]]
    metadata_signals: dict[str, Any]
    artifact_files: dict[str, str]
    processing_ms: int
    runtime_mode: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
