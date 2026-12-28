import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ResponsibleAIDisclaimer } from "../../components/forensics/ResponsibleAIDisclaimer";
import { ProbabilityGauge } from "../../components/forensics/ProbabilityGauge";
import { DisagreementBadge } from "../../components/forensics/DisagreementBadge";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import { ROUTES } from "../../routes/routePaths";

interface SharedPayload {
  report_id: string;
  title: string;
  expires_at: string;
  artifacts: Record<string, string>;
  disclaimer: string;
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
    limitations: string[];
  };
}

export const SharedReportPage: React.FC = () => {
  const { shareToken = "" } = useParams();
  const [data, setData] = useState<SharedPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiRequest<SharedPayload>(ENDPOINTS.sharedReport(shareToken))
      .then(setData)
      .catch((e) => setError(e instanceof Error ? e.message : "Share link unavailable"));
  }, [shareToken]);

  if (error) return <div className="container" style={{ paddingTop: 48 }}><div className="alert-error">{error}</div></div>;
  if (!data) return <div className="container" style={{ paddingTop: 48 }}><div className="spinner" /></div>;

  const s = data.report.summary;
  return (
    <div className="container stack" style={{ padding: "32px 24px", maxWidth: 960, gap: 20 }}>
      <div className="row-between" style={{ flexWrap: "wrap", gap: 10 }}>
        <Link to={ROUTES.home} className="brand">
          <img src="/favicon.svg" alt="DeepTrace AI" width={28} height={28} />
          <span>DeepTrace AI</span>
        </Link>
        <span className="badge badge-cyan">Read-Only Shared Report</span>
      </div>
      <ResponsibleAIDisclaimer text={data.disclaimer} />
      <div className="card stack">
        <div className="row-between" style={{ flexWrap: "wrap", gap: 10 }}>
          <h1 className="page-title" style={{ margin: 0 }}>{data.title}</h1>
          <DisagreementBadge level={s.model_disagreement} index={s.disagreement_index} />
        </div>
        <div className="grid-2" style={{ alignItems: "center" }}>
          <ProbabilityGauge
            score={s.manipulation_likelihood}
            ciLow={s.confidence_interval_95?.[0]}
            ciHigh={s.confidence_interval_95?.[1]}
            band={s.likelihood_band}
            bandLabel={s.likelihood_band_label}
          />
          <p style={{ margin: 0, color: "var(--text-secondary)" }}>{s.narrative}</p>
        </div>
        {data.artifacts?.fused_overlay && (
          <div className="grid-2">
            <div><div className="field-label">Original</div><img src={data.artifacts.original} alt="Original" style={{ width: "100%", borderRadius: 10 }} /></div>
            <div><div className="field-label">Fused Anomaly Overlay</div><img src={data.artifacts.fused_overlay} alt="Overlay" style={{ width: "100%", borderRadius: 10 }} /></div>
          </div>
        )}
        <div>
          <div className="field-label">Known Limitations</div>
          <ul style={{ margin: 0, paddingLeft: 18, color: "var(--text-secondary)", fontSize: "0.86rem" }}>
            {(data.report.limitations || []).map((l) => <li key={l}>{l}</li>)}
          </ul>
        </div>
      </div>
    </div>
  );
};
