import React, { useEffect, useState } from "react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { DisagreementBadge } from "../../../components/forensics/DisagreementBadge";
import { apiRequest } from "../../../services/apiClient";
import type { ModelChannel } from "../../../types/analysis";
import { formatPct } from "../../../utils/formatScore";

interface ModelsPayload {
  manipulation_likelihood: number | null;
  confidence_interval_95: [number | null, number | null];
  model_disagreement: string;
  disagreement_index: number;
  runtime_mode: string;
  models: Record<string, ModelChannel>;
}

export const ModelBreakdownPage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [data, setData] = useState<ModelsPayload | null>(null);

  useEffect(() => {
    apiRequest<ModelsPayload>(`/analyses/${analysis.id}/models`).then(setData).catch(() => {});
  }, [analysis.id, analysis.status]);

  if (!data) return <div className="card row"><div className="spinner" /><span>Loading model breakdown...</span></div>;

  return (
    <div className="stack">
      <div className="card row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <h3 className="section-title" style={{ margin: "0 0 4px" }}>CNN vs. Vision Transformer Ensemble</h3>
          <div style={{ fontSize: "0.84rem", color: "var(--text-secondary)" }}>
            Runtime mode: <code className="mono">{data.runtime_mode}</code> · Calibrated likelihood:{" "}
            <strong className="mono">{formatPct(data.manipulation_likelihood)}</strong>
          </div>
        </div>
        <DisagreementBadge level={data.model_disagreement} index={data.disagreement_index} />
      </div>

      <div className="grid-2">
        {Object.entries(data.models).map(([key, m]) => (
          <div key={key} className="card stack" style={{ gap: 10 }}>
            <div className="row-between">
              <h4 style={{ margin: 0 }}>{m.display_name}</h4>
              <span className="mono" style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--accent-cyan)" }}>{formatPct(m.score)}</span>
            </div>
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${Math.max(4, m.score * 100)}%` }} />
            </div>
            <div className="row" style={{ flexWrap: "wrap", gap: 6 }}>
              <span className="badge badge-indigo">{m.model}</span>
              <span className="badge badge-slate">Weight: {(m.weight * 100).toFixed(0)}%</span>
              <span className="badge badge-amber">{m.runtime_mode}</span>
            </div>
            <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--text-secondary)" }}>{m.calibration_note}</p>
            <div className="card-elevated mono" style={{ fontSize: "0.75rem", padding: 10, color: "var(--text-secondary)" }}>
              {Object.entries(m.details || {}).map(([dk, dv]) => (
                <div key={dk} className="row-between"><span>{dk}</span><span style={{ color: "var(--text-primary)" }}>{String(dv)}</span></div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
