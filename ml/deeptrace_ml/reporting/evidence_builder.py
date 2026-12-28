from __future__ import annotations

STANDARD_DISCLAIMER = (
    "DeepTrace AI provides a probabilistic estimate of potential AI manipulation indicators. "
    "Results are NOT definitive proof of authenticity or forgery and must be corroborated by "
    "independent provenance verification and qualified human review."
)

STANDARD_LIMITATIONS = [
    "Social media recompression, screenshots, and resizing degrade spatial and ELA residual cues.",
    "Beauty filters, HDR sharpening, and stylized lighting can elevate anomaly scores on authentic media.",
    "Unseen generative architectures may evade patterns reflected in current forensic models.",
    "Scores reflect signal-calibrated baseline weights unless fine-tuned checkpoints are loaded in ml/weights/.",
]


def build_evidence_summary(likelihood_band: str, model_disagreement: str, quality_warnings: list[str]) -> str:
    band_text = likelihood_band.replace("_", " ").title()
    parts = [f"Ensemble assessment placed this media in the '{band_text}' band with {model_disagreement} inter-model disagreement."]
    if quality_warnings:
        formatted = ", ".join(w.replace("_", " ") for w in quality_warnings)
        parts.append(f"Confidence intervals were widened due to media quality factors: {formatted}.")
    else:
        parts.append("No major image/video degradation flags were triggered during quality screening.")
    return " ".join(parts)
