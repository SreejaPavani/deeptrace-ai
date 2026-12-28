import React from "react";
import { AlertCircle } from "lucide-react";

export const LimitationsPage: React.FC = () => (
  <div className="container stack" style={{ paddingTop: 36, gap: 20 }}>
    <div>
      <span className="badge badge-amber">Transparency &amp; Risk</span>
      <h1 className="page-title" style={{ marginTop: 8 }}>Known Limitations &amp; Failure Modes</h1>
      <p className="page-subtitle">Understanding when automated deepfake detectors can be uncertain or wrong.</p>
    </div>
    <div className="grid-2">
      {[
        { title: "Heavy Recompression & Screenshots", body: "Social platforms apply repeated H.264/JPEG transcoding that erases fine noise floors and flattens ELA differentials, lowering signal reliability." },
        { title: "Beauty Filters & HDR Processing", body: "Smartphone portrait modes, denoising, and skin-smoothing filters resemble synthetic texture patterns and can produce false positives." },
        { title: "Unseen Generative Models", body: "Rapidly evolving diffusion and video synthesis architectures may leave artifacts outside a model's training distribution." },
        { title: "Baseline vs. Fine-Tuned Weights", body: "Out of the box, DeepTrace runs in transparent signal-calibrated baseline mode until domain-specific checkpoints are mounted in ml/weights/." },
      ].map((item) => (
        <div key={item.title} className="card row" style={{ alignItems: "flex-start", gap: 12 }}>
          <AlertCircle size={20} color="#f59e0b" style={{ flexShrink: 0, marginTop: 3 }} />
          <div>
            <h3 style={{ margin: "0 0 6px", fontSize: "1rem" }}>{item.title}</h3>
            <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--text-secondary)" }}>{item.body}</p>
          </div>
        </div>
      ))}
    </div>
  </div>
);
