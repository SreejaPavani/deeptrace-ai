import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import { ResponsibleAIDisclaimer } from "../../components/forensics/ResponsibleAIDisclaimer";

interface ModelInfo {
  id: string;
  name: string;
  architecture: string;
  version: string;
  status: string;
  runtime_mode: string;
  checkpoint_found: boolean;
  weight: number;
  modalities: string[];
  known_limitations: string[];
}

export const ModelCardsPage: React.FC = () => {
  const [models, setModels] = useState<ModelInfo[]>([]);
  useEffect(() => {
    apiRequest<{ models: ModelInfo[] }>(ENDPOINTS.modelsInfo).then((r) => setModels(r.models)).catch(() => {});
  }, []);

  return (
    <div className="container stack" style={{ paddingTop: 36, gap: 20 }}>
      <div className="row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <span className="badge badge-cyan">Open Documentation</span>
          <h1 className="page-title" style={{ marginTop: 8 }}>Model Cards</h1>
          <p className="page-subtitle">Live metadata pulled from the DeepTrace AI model registry.</p>
        </div>
        {models.length > 0 && (
          <div className="card" style={{ padding: "10px 16px" }}>
            <div style={{ fontSize: "0.72rem", color: "var(--text-muted)", fontWeight: 700, textTransform: "uppercase" }}>Total Ensemble Weight</div>
            <div className="mono" style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--accent-primary)" }}>
              {Math.round(models.reduce((sum, m) => sum + (m.weight || 0), 0) * 100)}%
            </div>
          </div>
        )}
      </div>
      <ResponsibleAIDisclaimer compact />
      <div className="grid-2">
        {models.map((m) => (
          <div key={m.id} className="card stack" style={{ gap: 10 }}>
            <div className="row-between">
              <h3 style={{ margin: 0 }}>{m.name}</h3>
              <span className="badge badge-emerald">{m.status}</span>
            </div>
            <div style={{ fontSize: "0.82rem", color: "var(--accent-cyan)" }}>{m.architecture}</div>
            <div className="row" style={{ flexWrap: "wrap", gap: 6 }}>
              <span className="badge badge-slate">v{m.version}</span>
              <span className="badge badge-indigo">Weight: {Math.round(m.weight * 100)}%</span>
              {m.modalities.map((mod) => (
                <span key={mod} className="badge badge-cyan">{mod}</span>
              ))}
              <span className="badge badge-amber">{m.runtime_mode}</span>
            </div>
            <div>
              <div style={{ fontSize: "0.78rem", color: "var(--text-muted)", marginBottom: 4 }}>Known limitations:</div>
              <ul style={{ margin: 0, paddingLeft: 18, fontSize: "0.84rem", color: "var(--text-secondary)" }}>
                {m.known_limitations.map((lim) => <li key={lim}>{lim}</li>)}
              </ul>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
