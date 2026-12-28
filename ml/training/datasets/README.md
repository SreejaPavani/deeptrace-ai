# Datasets & Ethics Guidelines

Training or fine-tuning DeepTrace AI models requires properly licensed datasets with documented consent/research terms:

- **FaceForensics++** (research license required)
- **DFDC (DeepFake Detection Challenge)**
- **Celeb-DF v2**
- **GenImage** (for diffusion/GAN-generated still images)

## Best Practices
- Split datasets by **subject/source identity**, not randomly by frame, to avoid leakage.
- Evaluate across JPEG qualities (`Q=50, 70, 90`) and H.264 CRF levels to measure robustness.
- Track Expected Calibration Error (ECE) and False Positive Rate across demographic groups before promoting checkpoints to `ml/weights/`.
