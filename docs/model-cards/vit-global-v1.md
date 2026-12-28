# Model Card: Vision Transformer Global Analyzer (`vit-global-v1`)

- **Model Family**: PyTorch Patch-Embedding Vision Transformer Encoder (`DeepTraceViTForensics` with optional ViT-B/16 checkpoint loading from `ml/weights/`)
- **Primary Signal**: Long-range patch self-similarity anomalies, lighting-angle inconsistencies, and cross-region coherence between facial foreground and surrounding background.
- **Explainability Output**: Attention rollout heatmap highlighting patch regions with elevated anomaly weight.
- **Runtime Fallback Note**: When no external checkpoint is mounted, the model executes a real PyTorch multi-head self-attention block over image patch descriptors derived from luminance, chromaticity, gradient, and spectral energy statistics. Mount fine-tuned deepfake ViT checkpoints in `ml/weights/` for production deployment.
- **Known Limitations**: Heavily cropped portraits without background context reduce global coherence signal strength.
- **Intended Use**: Combined with CNN spatial, frequency, and temporal analyzers to surface both agreement and disagreement signals.
