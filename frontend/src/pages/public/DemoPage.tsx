import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { HeatmapViewer } from "../../components/forensics/HeatmapViewer";
import { ProbabilityGauge } from "../../components/forensics/ProbabilityGauge";
import { DisagreementBadge } from "../../components/forensics/DisagreementBadge";
import { apiRequest } from "../../services/apiClient";
import { ROUTES } from "../../routes/routePaths";
import type { RegionFinding } from "../../types/forensics";

interface SharedDemoPayload {
  report_id: string;
  title: string;
  artifacts: Record<string, string>;
  report: {
    summary: {
      manipulation_likelihood: number;
      confidence_interval_95: [number, number];
      likelihood_band: string;
      likelihood_band_label: string;
      model_disagreement: string;
      disagreement_index: number;
      narrative: string;
    };
    suspicious_regions: Array<{
      label: string;
      artifact_type: string;
      score: number;
      bbox: [number, number, number, number];
      frame_index: number;
      timestamp_sec: number;
      explanation: string;
    }>;
  };
}

export const DemoPage: React.FC = () => {
  const [data, setData] = useState<SharedDemoPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiRequest<SharedDemoPayload>("/shared/reports/demo-forensic-report-2026")
      .then(setData)
      .catch((e) => setError(e instanceof Error ? e.message : "Demo sample unavailable"));
  }, []);

  if (error) {
    return (
      <div className="container" style={{ paddingTop: 40 }}>
        <div className="alert-error">{error}</div>
        <p style={{ marginTop: 14, color: "var(--text-secondary)" }}>
          Sign in to the workspace to upload and analyze media directly.
        </p>
        <Link to={ROUTES.login} className="btn btn-primary">Sign In</Link>
      </div>
    );
  }
  if (!data) {
    return (
      <div className="container" style={{ paddingTop: 48 }}>
        <div className="card row" style={{ justifyContent: "center" }}>
          <div className="spinner" /><span>Loading interactive demo forensic report...</span>
        </div>
      </div>
    );
  }

  const s = data.report.summary;
  const regions: RegionFinding[] = (data.report.suspicious_regions || []).map((r, i) => ({
    id: `demo-reg-${i}`,
    label: r.label,
    artifact_type: r.artifact_type,
    x: r.bbox[0],
    y: r.bbox[1],
    width: r.bbox[2],
    height: r.bbox[3],
    score: r.score,
    frame_index: r.frame_index,
    timestamp_sec: r.timestamp_sec,
    explanation: r.explanation,
  }));

  return (
    <div className="container stack" style={{ paddingTop: 32, gap: 20 }}>
      <div className="row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <span className="badge badge-cyan">Interactive Public Demo</span>
          <h1 className="page-title" style={{ marginTop: 8 }}>{data.title}</h1>
          <p className="page-subtitle">Real PyTorch + OpenCV output from the seeded sample portrait.</p>
        </div>
        <div className="row">
          <Link to={ROUTES.sharedReport("demo-forensic-report-2026")} className="btn btn-sm">Open Share View</Link>
          <Link to={ROUTES.login} className="btn btn-primary btn-sm">Analyze Your Own Media</Link>
        </div>
      </div>

      <div className="grid-3">
        <div className="card" style={{ display: "grid", placeItems: "center" }}>
          <ProbabilityGauge
            score={s.manipulation_likelihood}
            ciLow={s.confidence_interval_95?.[0]}
            ciHigh={s.confidence_interval_95?.[1]}
            band={s.likelihood_band}
            bandLabel={s.likelihood_band_label}
          />
        </div>
        <div className="card stack" style={{ gridColumn: "span 2", justifyContent: "center" }}>
          <div className="row-between">
            <h3 className="section-title" style={{ margin: 0 }}>Probabilistic Assessment Narrative</h3>
            <DisagreementBadge level={s.model_disagreement} index={s.disagreement_index} />
          </div>
          <p style={{ margin: 0, color: "var(--text-secondary)" }}>{s.narrative}</p>
          <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--text-muted)" }}>
            Toggle layers below—Fused Anomaly, Grad-CAM (CNN), ViT Attention, ELA Residual, and 2D FFT Spectrum—or enable Split Compare to slide directly against the original image.
          </p>
        </div>
      </div>

      <div className="card">
        <HeatmapViewer overlays={data.artifacts} regions={regions} />
      </div>
    </div>
  );
};
