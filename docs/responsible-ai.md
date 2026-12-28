# Responsible AI Policy

DeepTrace AI is built strictly as a **probabilistic decision-support tool**.

## Core Commitments

1. **No Binary Verdicts**: Neither the UI, API, nor PDF reports label media as definitively "FAKE" or "REAL". Every output presents a calibrated likelihood estimate, a 95% confidence interval, and a qualitative indicator band.
2. **Uncertainty & Disagreement First**: When CNN spatial features, Vision Transformer patch analysis, and frequency/temporal analyzers diverge, the platform surfaces a `moderate` or `high` model disagreement indicator alongside media quality warnings (e.g., heavy compression, low face resolution).
3. **Human-in-the-Loop**: Forensic conclusions must always be corroborated by independent provenance checks, source verification, and qualified human review.
4. **Transparency of Limitations**: Re-encoded social media videos, stylized photography, low-light footage, and unseen generative architectures can cause both false positives and false negatives.
5. **Privacy & Data Minimization**: Uploaded media can be deleted immediately or auto-purged on configurable retention windows. All uploads, exports, share links, and deletions are recorded in the audit trail.
