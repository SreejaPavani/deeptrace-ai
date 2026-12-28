# Model Card: CNN Spatial Artifact Detector (`cnn-spatial-v1`)

- **Model Family**: PyTorch Convolutional Neural Network (`DeepTraceSpatialCNN` with optional `EfficientNet-B4` checkpoint loading from `ml/weights/`)
- **Primary Signal**: High-frequency residual textures, blending boundaries, localized noise variance, and Error Level Analysis (ELA) spatial cues.
- **Explainability Output**: Grad-CAM-style spatial saliency overlay normalized to `[0, 1]` and converted into suspicious bounding boxes.
- **Runtime Fallback Note**: When no fine-tuned external checkpoint file is present in `ml/weights/`, the detector combines deterministic PyTorch multi-branch high-pass residual convolutions with calibrated OpenCV spatial/ELA/Laplacian statistics so every image and frame produces reproducible, real signal measurements. Mount fine-tuned checkpoints trained on licensed datasets (e.g., FaceForensics++, DFDC, GenImage) for production benchmark accuracy.
- **Known Limitations**: Sensitive to aggressive JPEG recompression, beauty filters, motion blur, and extreme low-light ISO noise.
- **Intended Use**: Probabilistic forensic screening alongside human review—never as standalone proof.
