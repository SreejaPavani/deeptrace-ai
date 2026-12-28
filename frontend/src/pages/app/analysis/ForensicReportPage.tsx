import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Download, FilePlus2, Share2, Trash2 } from "lucide-react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { apiRequest, withAuthToken } from "../../../services/apiClient";
import type { ForensicReportItem } from "../../../types/report";

export const ForensicReportPage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [reports, setReports] = useState<ForensicReportItem[]>([]);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  const load = async () => {
    const res = await apiRequest<{ items: ForensicReportItem[] }>(`/reports?analysis_id=${analysis.id}`);
    setReports(res.items);
  };

  useEffect(() => { void load(); }, [analysis.id]);

  const generate = async () => {
    setBusy(true);
    setMsg(null);
    try {
      await apiRequest(`/analyses/${analysis.id}/reports`, {
        method: "POST",
        body: JSON.stringify({ title: `Forensic Report — ${analysis.title}`, include_heatmaps: true }),
      });
      setMsg("Forensic PDF & JSON report generated.");
      await load();
    } finally {
      setBusy(false);
    }
  };

  const share = async (reportId: string) => {
    await apiRequest(`/reports/${reportId}/share`, {
      method: "POST",
      body: JSON.stringify({ expires_in_hours: 72 }),
    });
    setMsg("Created 72-hour read-only share link.");
    await load();
  };

  const revoke = async (reportId: string, shareId: string) => {
    await apiRequest(`/reports/${reportId}/share/${shareId}`, { method: "DELETE" });
    await load();
  };

  return (
    <div className="stack">
      <div className="card row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <h3 className="section-title" style={{ margin: "0 0 4px" }}>Forensic Analysis Reports</h3>
          <p style={{ margin: 0, fontSize: "0.86rem", color: "var(--text-secondary)" }}>
            Generate downloadable PDF/JSON reports with embedded anomaly overlays and mandatory probabilistic disclaimers.
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={generate} disabled={busy || analysis.status !== "completed"}>
          <FilePlus2 size={16} /> {busy ? "Generating..." : "Generate New Report"}
        </button>
      </div>

      {msg && <div className="alert-success">{msg}</div>}

      {reports.length === 0 ? (
        <div className="card"><p style={{ margin: 0, color: "var(--text-secondary)" }}>No reports generated for this analysis yet.</p></div>
      ) : (
        reports.map((r) => (
          <div key={r.id} className="card stack">
            <div className="row-between" style={{ flexWrap: "wrap", gap: 10 }}>
              <div>
                <strong>{r.title}</strong>
                <div className="mono" style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{r.id}</div>
              </div>
              <div className="row" style={{ gap: 8, flexWrap: "wrap" }}>
                <a className="btn btn-sm" href={withAuthToken(r.pdf_url)} target="_blank" rel="noreferrer"><Download size={14} /> Download PDF</a>
                <a className="btn btn-sm" href={withAuthToken(r.json_url)} target="_blank" rel="noreferrer"><Download size={14} /> Export JSON</a>
                <button type="button" className="btn btn-sm" onClick={() => share(r.id)}><Share2 size={14} /> Create Share Link</button>
              </div>
            </div>
            {r.share_links.length > 0 && (
              <div className="stack" style={{ gap: 6 }}>
                <div className="field-label" style={{ marginBottom: 0 }}>Active Read-Only Share Links</div>
                {r.share_links.map((s) => (
                  <div key={s.id} className="row-between card-elevated" style={{ padding: "8px 12px" }}>
                    <Link to={s.share_url} className="mono" style={{ fontSize: "0.8rem" }}>{s.share_url}</Link>
                    <button type="button" className="btn btn-danger btn-sm" onClick={() => revoke(r.id, s.id)}><Trash2 size={13} /> Revoke</button>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
};
