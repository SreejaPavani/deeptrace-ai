# Threat Model

| Threat | Mitigation |
| :--- | :--- |
| Malicious or oversized file uploads | MIME/extension allowlist, byte-size limits, SHA-256 hashing, server-side re-decoding through OpenCV/Pillow |
| Path traversal in media/report downloads | Storage keys generated via UUIDs; database lookup enforces ownership before serving bytes |
| Unauthorized cross-account access | JWT bearer auth + hashed API keys; per-resource ownership checks and role guard on `/admin/*` |
| Misinterpretation as legal proof | Mandatory probabilistic disclaimers in UI, JSON schema, shared links, and PDF reports |
| Stale shared forensic links | Cryptographically random share tokens with explicit expiration timestamps and one-click revocation |
| Data retention / privacy exposure | Configurable auto-delete window and manual hard delete removing originals and derived heatmaps/crops |
| Adversarial post-processing (recompression, crop) | Quality warnings (`high_recompression_detected`, `low_resolution_face_crop`) widen confidence intervals |
