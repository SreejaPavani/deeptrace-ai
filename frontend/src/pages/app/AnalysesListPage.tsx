import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search, UploadCloud } from "lucide-react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { AnalysisSummary } from "../../types/analysis";
import { bandBadgeClass, formatPct } from "../../utils/formatScore";
import { ROUTES } from "../../routes/routePaths";

export const AnalysesListPage: React.FC = () => {
  const [items, setItems] = useState<AnalysisSummary[]>([]);
  const [q, setQ] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (typeFilter) params.set("media_type", typeFilter);
    const res = await apiRequest<{ items: AnalysisSummary[] }>(`${ENDPOINTS.analyses}?${params.toString()}`);
    setItems(res.items);
    setLoading(false);
  };

  useEffect(() => {
    void load();
  }, [typeFilter]);

  return (
    <div className="stack">
      <div className="row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <h1 className="page-title">Analyses History</h1>
          <p className="page-subtitle">Search and filter submitted images and videos.</p>
        </div>
        <Link to={ROUTES.upload} className="btn btn-primary btn-sm"><UploadCloud size={15} /> New Analysis</Link>
      </div>

      <div className="card row" style={{ flexWrap: "wrap", gap: 10 }}>
        <div style={{ flex: 1, minWidth: 220, position: "relative" }}>
          <input
            className="input"
            placeholder="Search by title..."
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && void load()}
          />
        </div>
        <select className="select" style={{ width: 160 }} value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
          <option value="">All types</option>
          <option value="image">Images</option>
          <option value="video">Videos</option>
        </select>
        <button type="button" className="btn btn-sm" onClick={() => void load()}><Search size={14} /> Search</button>
      </div>

      <div className="card table-wrap">
        {loading ? (
          <div className="row"><div className="spinner" /><span>Loading...</span></div>
        ) : (
          <table className="dt-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Type</th>
                <th>Status</th>
                <th>Likelihood</th>
                <th>Band</th>
                <th>Disagreement</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {items.map((a) => (
                <tr key={a.id}>
                  <td>
                    <div style={{ fontWeight: 600 }}>{a.title}</div>
                    <div className="mono" style={{ fontSize: "0.72rem", color: "var(--text-muted)" }}>{a.id}</div>
                  </td>
                  <td><span className="badge badge-indigo">{a.media_type}</span></td>
                  <td><span className="badge badge-slate">{a.status}</span></td>
                  <td className="mono">{formatPct(a.assessment.manipulation_likelihood)}</td>
                  <td><span className={bandBadgeClass(a.assessment.likelihood_band)}>{a.assessment.likelihood_band_label}</span></td>
                  <td><span className="badge badge-slate">{a.assessment.model_disagreement || "—"}</span></td>
                  <td style={{ textAlign: "right" }}>
                    <Link to={`${ROUTES.analysis(a.id)}/overview`} className="btn btn-sm">Open</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
