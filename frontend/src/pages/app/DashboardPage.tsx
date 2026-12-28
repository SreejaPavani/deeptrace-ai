import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Activity, FileText, Film, Image as ImageIcon, UploadCloud } from "lucide-react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { AnalysisSummary } from "../../types/analysis";
import { bandBadgeClass, formatPct } from "../../utils/formatScore";
import { ROUTES } from "../../routes/routePaths";

export const DashboardPage: React.FC = () => {
  const [items, setItems] = useState<AnalysisSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest<{ items: AnalysisSummary[] }>(`${ENDPOINTS.analyses}?limit=10`)
      .then((r) => setItems(r.items))
      .finally(() => setLoading(false));
  }, []);

  const completed = items.filter((a) => a.status === "completed");
  const videos = items.filter((a) => a.media_type === "video").length;
  const images = items.filter((a) => a.media_type === "image").length;
  const avgScore =
    completed.length > 0
      ? completed.reduce((acc, a) => acc + (a.assessment.manipulation_likelihood || 0), 0) / completed.length
      : null;

  return (
    <div className="stack" style={{ gap: 22 }}>
      <div className="row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <h1 className="page-title">Forensics Dashboard</h1>
          <p className="page-subtitle">Overview of recent media evaluations and probabilistic indicator trends.</p>
        </div>
        <Link to={ROUTES.upload} className="btn btn-primary"><UploadCloud size={16} /> Upload Image or Video</Link>
      </div>

      <div className="grid-4">
        {[
          { label: "Total Analyses", value: String(items.length), icon: <Activity size={18} color="#0f766e" /> },
          { label: "Images Screened", value: String(images), icon: <ImageIcon size={18} color="#b45309" /> },
          { label: "Videos Screened", value: String(videos), icon: <Film size={18} color="#c2410c" /> },
          { label: "Avg Likelihood Est.", value: formatPct(avgScore), icon: <FileText size={18} color="#047857" /> },
        ].map((kpi) => (
          <div key={kpi.label} className="card">
            <div className="row-between" style={{ marginBottom: 8 }}>
              <span style={{ fontSize: "0.78rem", color: "var(--text-secondary)", fontWeight: 600 }}>{kpi.label}</span>
              {kpi.icon}
            </div>
            <div className="mono" style={{ fontSize: "1.6rem", fontWeight: 800 }}>{kpi.value}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="row-between" style={{ marginBottom: 14 }}>
          <h2 className="section-title" style={{ margin: 0 }}>Recent Forensic Analyses</h2>
          <Link to={ROUTES.analyses} style={{ fontSize: "0.84rem" }}>View all →</Link>
        </div>
        {loading ? (
          <div className="row"><div className="spinner" /><span>Loading analyses...</span></div>
        ) : items.length === 0 ? (
          <p style={{ color: "var(--text-secondary)", margin: 0 }}>No analyses yet. Upload an image or video to begin.</p>
        ) : (
          <div className="table-wrap">
            <table className="dt-table">
              <thead>
                <tr>
                  <th>Media</th>
                  <th>Type</th>
                  <th>Status</th>
                  <th>Likelihood (95% CI)</th>
                  <th>Indicator Band</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((a) => (
                  <tr key={a.id}>
                    <td>
                      <div className="row" style={{ gap: 10 }}>
                        {a.thumbnail_url ? (
                          <img src={a.thumbnail_url} alt="" style={{ width: 44, height: 32, borderRadius: 6, objectFit: "cover" }} />
                        ) : (
                          <div style={{ width: 44, height: 32, borderRadius: 6, background: "#efebe2" }} />
                        )}
                        <div>
                          <div style={{ fontWeight: 600 }}>{a.title}</div>
                          <div className="mono" style={{ fontSize: "0.72rem", color: "var(--text-muted)" }}>{a.id}</div>
                        </div>
                      </div>
                    </td>
                    <td><span className="badge badge-indigo">{a.media_type}</span></td>
                    <td><span className="badge badge-slate">{a.status}</span></td>
                    <td className="mono">
                      {formatPct(a.assessment.manipulation_likelihood)}
                      {a.assessment.confidence_interval_95 && (
                        <span style={{ color: "var(--text-muted)", fontSize: "0.76rem", marginLeft: 6 }}>
                          [{formatPct(a.assessment.confidence_interval_95[0], 0)}–{formatPct(a.assessment.confidence_interval_95[1], 0)}]
                        </span>
                      )}
                    </td>
                    <td><span className={bandBadgeClass(a.assessment.likelihood_band)}>{a.assessment.likelihood_band_label}</span></td>
                    <td style={{ textAlign: "right" }}>
                      <Link to={`${ROUTES.analysis(a.id)}/overview`} className="btn btn-sm">Inspect</Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
