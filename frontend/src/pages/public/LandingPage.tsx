import React from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Cpu, Eye, FileText, ScanFace, ShieldCheck, UploadCloud } from "lucide-react";
import { ResponsibleAIDisclaimer } from "../../components/forensics/ResponsibleAIDisclaimer";
import { ROUTES } from "../../routes/routePaths";

export const LandingPage: React.FC = () => (
  <>
    <section className="hero">
      <div className="container">
        <span className="badge badge-cyan">Multimodal Media Forensics</span>
        <h1>
          Probabilistic Deepfake &amp;<br />
          <span style={{ color: "var(--accent-primary)" }}>
            AI Media Forensics Platform
          </span>
        </h1>
        <p style={{ maxWidth: 660, color: "var(--text-secondary)", fontSize: "1.06rem", marginBottom: 28 }}>
          Upload images or videos to inspect spatial residuals, Vision Transformer patch coherence, Error Level Analysis, FFT spectra, facial inconsistencies, and frame-by-frame temporal anomalies—presented transparently with confidence intervals and model disagreement.
        </p>
        <div className="row" style={{ flexWrap: "wrap", gap: 12, marginBottom: 28 }}>
          <Link to={ROUTES.upload} className="btn btn-primary">
            <UploadCloud size={17} /> Start Forensic Analysis
          </Link>
          <Link to={ROUTES.demo} className="btn">
            Explore Interactive Demo <ArrowRight size={16} />
          </Link>
          <Link to={ROUTES.methodology} className="btn">How It Works</Link>
        </div>
        <ResponsibleAIDisclaimer />
      </div>
    </section>

    <section className="container" style={{ paddingBottom: 40 }}>
      <h2 className="section-title" style={{ fontSize: "1.25rem", marginBottom: 18 }}>Multimodal Forensic Capabilities</h2>
      <div className="grid-3">
        {[
          { icon: <Cpu size={20} color="#0f766e" />, title: "CNN + ViT Ensemble", text: "Combines PyTorch high-pass SRM residual convolutions with Vision Transformer patch self-attention and explicit disagreement metrics." },
          { icon: <Eye size={20} color="#b45309" />, title: "Explainable Overlays", text: "Inspect Grad-CAM saliency, ViT attention rollout, ELA compression maps, 2D FFT spectra, and suspicious ROI bounding boxes." },
          { icon: <ScanFace size={20} color="#047857" />, title: "Facial & Temporal Checks", text: "Detects faces to evaluate bilateral symmetry, sharpness mismatch, Lab color shift, eye-zone contrast, and video frame-to-frame jitter." },
          { icon: <FileText size={20} color="#c2410c" />, title: "Forensic PDF & JSON Reports", text: "Export audit-ready reports with embedded heatmaps, quality flags, limitations, and expiring read-only share links." },
          { icon: <ShieldCheck size={20} color="#0f766e" />, title: "Responsible AI by Design", text: "Zero binary 'FAKE/REAL' claims. Every result surfaces a 95% confidence interval, indicator band, and human-in-the-loop guidance." },
          { icon: <UploadCloud size={20} color="#92400e" />, title: "API & Batch Workflows", text: "Screen single assets or bulk batches through REST/WebSocket pipelines with API keys, webhooks, and configurable retention." },
        ].map((f) => (
          <div key={f.title} className="card stack" style={{ gap: 10 }}>
            <div style={{ width: 38, height: 38, borderRadius: 10, background: "#efebe2", border: "1px solid #dfd9ce", display: "grid", placeItems: "center" }}>
              {f.icon}
            </div>
            <h3 style={{ margin: 0, fontSize: "1rem" }}>{f.title}</h3>
            <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--text-secondary)" }}>{f.text}</p>
          </div>
        ))}
      </div>
    </section>

    <section className="container" style={{ paddingTop: 12 }}>
      <div className="card row-between" style={{ flexWrap: "wrap", gap: 16 }}>
        <div>
          <h3 style={{ margin: "0 0 4px" }}>Probabilistic Indicator Bands</h3>
          <p style={{ margin: 0, fontSize: "0.86rem", color: "var(--text-secondary)" }}>
            Scores map to transparent uncertainty tiers rather than binary claims.
          </p>
        </div>
        <div className="row" style={{ flexWrap: "wrap", gap: 8 }}>
          <span className="badge badge-emerald">0–25% Low Indicators</span>
          <span className="badge badge-slate">25–45% Inconclusive</span>
          <span className="badge badge-amber">45–65% Moderate</span>
          <span className="badge badge-red">65–100% Elevated / High</span>
        </div>
      </div>
    </section>
  </>
);
