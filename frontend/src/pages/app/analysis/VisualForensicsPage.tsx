import React, { useEffect, useState } from "react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { HeatmapViewer } from "../../../components/forensics/HeatmapViewer";
import { apiRequest } from "../../../services/apiClient";
import type { RegionFinding } from "../../../types/forensics";
import { formatLabel, formatPct } from "../../../utils/formatScore";

interface VisualResponse {
  overlays: Record<string, string>;
  regions: RegionFinding[];
}

export const VisualForensicsPage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [data, setData] = useState<VisualResponse | null>(null);

  useEffect(() => {
    apiRequest<VisualResponse>(`/analyses/${analysis.id}/visual-forensics`).then(setData).catch(() => {});
  }, [analysis.id, analysis.status]);

  if (!data) return <div className="card row"><div className="spinner" /><span>Loading visual forensics...</span></div>;

  return (
    <div className="stack" style={{ gap: 20 }}>
      <div className="card">
        <HeatmapViewer overlays={data.overlays} regions={data.regions} />
      </div>

      <div className="card stack">
        <h3 className="section-title" style={{ margin: 0 }}>Flagged Suspicious Regions ({data.regions.length})</h3>
        {data.regions.length === 0 ? (
          <p style={{ margin: 0, color: "var(--text-secondary)" }}>No localized regions exceeded anomaly threshold.</p>
        ) : (
          <div className="grid-2">
            {data.regions.map((r) => (
              <div key={r.id} className="card-elevated stack" style={{ gap: 6 }}>
                <div className="row-between">
                  <strong>{r.label}</strong>
                  <span className={r.score >= 0.65 ? "badge badge-red" : "badge badge-amber"}>{formatPct(r.score)}</span>
                </div>
                <div className="row" style={{ gap: 8, fontSize: "0.75rem", color: "var(--text-muted)" }}>
                  <span className="badge badge-slate">{formatLabel(r.artifact_type)}</span>
                  <span className="mono">bbox [{r.x.toFixed(2)}, {r.y.toFixed(2)}, {r.width.toFixed(2)}, {r.height.toFixed(2)}]</span>
                </div>
                <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--text-secondary)" }}>{r.explanation}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
