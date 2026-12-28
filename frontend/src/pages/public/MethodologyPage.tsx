import React from "react";
import { ResponsibleAIDisclaimer } from "../../components/forensics/ResponsibleAIDisclaimer";

export const MethodologyPage: React.FC = () => (
  <div className="container stack" style={{ paddingTop: 36, gap: 20 }}>
    <div>
      <span className="badge badge-indigo">Technical Methodology</span>
      <h1 className="page-title" style={{ marginTop: 8 }}>How DeepTrace AI Evaluates Media</h1>
      <p className="page-subtitle">A multi-channel fusion of spatial, spectral, compression, facial, and temporal forensics.</p>
    </div>
    <ResponsibleAIDisclaimer />
    <div className="grid-2">
      {[
        { title: "1. Preprocessing & Quality Screening", body: "Images and sampled video frames pass through EXIF-aware loading, OpenCV blur/luminance/8x8 blockiness checks, and optional C2PA Content Credentials marker scanning. Quality flags widen confidence intervals automatically." },
        { title: "2. Spatial Residual CNN (PyTorch)", body: "Fixed Steganalysis Rich Model (SRM) high-pass kernels expose micro-noise discontinuities, blending borders, and chroma gradient mismatches, producing Grad-CAM-style saliency heatmaps." },
        { title: "3. Vision Transformer Patch Attention", body: "A 12x12 lattice of patch descriptors (color, Lab, Sobel, Laplacian, FFT high-band ratio) feeds a PyTorch multi-head self-attention block to highlight globally inconsistent patches." },
        { title: "4. ELA, 2D FFT & Temporal Consistency", body: "Error Level Analysis quantifies JPEG recompression variance; Hann-windowed 2D FFT inspects periodic upsampling peaks; video clips add inter-frame luminance jitter and histogram drift analysis." },
      ].map((item) => (
        <div key={item.title} className="card stack" style={{ gap: 8 }}>
          <h3 style={{ margin: 0, color: "var(--accent-cyan)" }}>{item.title}</h3>
          <p style={{ margin: 0, color: "var(--text-secondary)", fontSize: "0.92rem" }}>{item.body}</p>
        </div>
      ))}
    </div>
  </div>
);
