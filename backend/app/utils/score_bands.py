from __future__ import annotations

from .disclaimers import BAND_COLORS, BAND_LABELS


def band_for_score(score: float | None) -> str:
    if score is None:
        return "inconclusive"
    if score < 0.25:
        return "low_indicators"
    if score < 0.45:
        return "inconclusive"
    if score < 0.65:
        return "moderate_indicators"
    if score < 0.85:
        return "elevated_indicators"
    return "high_indicators"


def band_meta(band_id: str | None) -> dict[str, str]:
    bid = band_id or "inconclusive"
    return {
        "id": bid,
        "label": BAND_LABELS.get(bid, "Inconclusive"),
        "color": BAND_COLORS.get(bid, "#64748b"),
    }
