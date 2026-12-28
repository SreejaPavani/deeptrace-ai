# Model Weights Directory

Place fine-tuned DeepTrace AI PyTorch checkpoints here when deploying with pretrained deepfake weights:

- `efficientnet_b4_forensics.pt` — CNN spatial detector weights
- `vit_b16_forensics.pt` — Vision Transformer global patch analyzer weights

If these files are absent, `deeptrace_ml` automatically operates in **signal-calibrated baseline mode**: it still executes real PyTorch multi-branch residual convolutions, PyTorch patch self-attention, OpenCV face/landmark detection, Error Level Analysis (ELA), FFT radial spectral analysis, and temporal frame consistency checks on every uploaded image or video, and records `runtime_mode: "signal_calibrated_baseline"` in the model metadata and forensic report so analysts always know the exact provenance of scores.
