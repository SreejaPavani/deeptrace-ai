import React, { useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, Eye, FileText, ScanFace } from "lucide-react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { ProbabilityGauge } from "../../../components/forensics/ProbabilityGauge";
import { DisagreementBadge } from "../../../components/forensics/DisagreementBadge";
import { formatLabel, formatPct } from "../../../utils/formatScore";
import { apiRequest } from "../../../services/apiClient";

export const AnalysisOverviewPage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [note, setNote] = useState("");
  const [noteStatus, setNoteStatus] = useState<string | null>(null);

  const a = analysis.assessment;
  const narrative = String((analysis.metadata_signals as Record<string, unknown> | undefined)?.summary_narrative || "");
  const modelEntries = Object.entries(analysis.model_breakdown || {});

  const submitNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!note.trim()) return;
    await apiRequest(`/analyses/${analysis.id}/feedback`, {
      method: "POST",
      body: JSON.stringify({ category: "analyst_note", notes: note }),
    });
    setNote("");
    setNoteStatus("Analyst note recorded in audit log.");
  };

  return (
    <div className="stack" style={{ gap: 20 }}>
      <div className="grid-3">
        <div className="card" style={{ display: "grid", placeItems: "center" }}>
          <ProbabilityGauge
            score={a.manipulation_likelihood}
            ciLow={a.confidence_interval_95?.[0]}
            ciHigh={a.confidence_interval_95?.[1]}
            band={a.likelihood_band}
            bandLabel={a.likelihood_band_label}
            color={a.likelihood_band_color}
          />
        </div>

        <div className="card stack" style={{ gridColumn: "span 2", justifyContent: "space-between" }}>
          <div className="stack" style={{ gap: 10 }}>
            <div className="row-between" style={{ flexWrap: "wrap", gap: 8 }}>
              <h3 className="section-title" style={{ margin: 0 }}>Probabilistic Assessment Summary</h3>
              <DisagreementBadge level={a.model_disagreement} index={a.disagreement_index} />
            </div>
            <p style={{ margin: 0, color: "var(--text-secondary)", fontSize: "0.93rem" }}>
              {narrative || analysis.status_message}
            </p>
            {a.media_quality_warnings.length > 0 && (
              <div className="row" style={{ flexWrap: "wrap", gap: 8 }}>
                {a.media_quality_warnings.map((w) => (
                  <span key={w} className="badge badge-amber">
                    <AlertTriangle size={12} /> {formatLabel(w)}
                  </span>
                ))}
              </div>
            )}
          </div>
          <div className="row" style={{ flexWrap: "wrap", gap: 10, paddingTop: 12, borderTop: "1px solid var(--border)" }}>
            <Link to="../visual-forensics" className="btn btn-primary btn-sm"><Eye size={14} /> Inspect Heatmaps</Link>
            <Link to="../faces" className="btn btn-sm"><ScanFace size={14} /> Face Artifacts</Link>
            <Link to="../report" className="btn btn-sm"><FileText size={14} /> Export Report</Link>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card stack">
          <h3 className="section-title" style={{ margin: 0 }}>Model Signal Breakdown</h3>
          {modelEntries.length === 0 ? (
            <p style={{ color: "var(--text-muted)", margin: 0 }}>Awaiting completed model inference.</p>
          ) : (
            modelEntries.map(([key, m]) => (
              <div key={key} style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                <div className="row-between" style={{ fontSize: "0.85rem" }}>
                  <span><strong>{m.display_name || m.model}</strong> <span style={{ color: "var(--text-muted)" }}>({(m.weight * 100).toFixed(0)}% weight)</span></span>
                  <span className="mono" style={{ fontWeight: 700 }}>{formatPct(m.score)}</span>
                </div>
                <div className="progress-track">
                  <div className="progress-fill" style={{ width: `${Math.max(4, m.score * 100)}%` }} />
                </div>
              </div>
            ))
          )}
        </div>

        <div className="card stack">
          <h3 className="section-title" style={{ margin: 0 }}>Human-in-the-Loop Analyst Note</h3>
          {noteStatus && <div className="alert-success">{noteStatus}</div>}
          <form className="stack" onSubmit={submitNote}>
            <textarea
              className="textarea"
              rows={3}
              required
              placeholder="Record corroborating source checks, lighting observations, or suspected false-positive causes..."
              value={note}
              onChange={(e) => setNote(e.target.value)}
            />
            <button type="submit" className="btn btn-sm" style={{ alignSelf: "flex-end" }}>Save Analyst Note</button>
          </form>
        </div>
      </div>
    </div>
  );
};
