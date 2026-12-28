import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Download, ExternalLink } from "lucide-react";
import { apiRequest, withAuthToken } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { ForensicReportItem } from "../../types/report";
import { ROUTES } from "../../routes/routePaths";

export const ReportsArchivePage: React.FC = () => {
  const [reports, setReports] = useState<ForensicReportItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest<{ items: ForensicReportItem[] }>(ENDPOINTS.reports)
      .then((r) => setReports(r.items))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="stack">
      <div>
        <h1 className="page-title">Forensic Reports Archive</h1>
        <p className="page-subtitle">Download PDF/JSON exports and manage shared report links.</p>
      </div>
      <div className="card table-wrap">
        {loading ? (
          <div className="row"><div className="spinner" /><span>Loading reports...</span></div>
        ) : reports.length === 0 ? (
          <p style={{ color: "var(--text-secondary)", margin: 0 }}>No reports generated yet.</p>
        ) : (
          <table className="dt-table">
            <thead>
              <tr><th>Report Title</th><th>ID</th><th>Active Shares</th><th>Exports</th></tr>
            </thead>
            <tbody>
              {reports.map((r) => (
                <tr key={r.id}>
                  <td>
                    <Link to={`${ROUTES.analysis(r.analysis_id)}/report`} style={{ fontWeight: 600 }}>{r.title}</Link>
                  </td>
                  <td className="mono" style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{r.id}</td>
                  <td>
                    {r.share_links.length > 0 ? (
                      <Link to={r.share_links[0].share_url} className="badge badge-cyan">
                        <ExternalLink size={12} /> {r.share_links.length} Active
                      </Link>
                    ) : (
                      <span className="badge badge-slate">None</span>
                    )}
                  </td>
                  <td>
                    <div className="row" style={{ gap: 6 }}>
                      <a href={withAuthToken(r.pdf_url)} className="btn btn-sm" target="_blank" rel="noreferrer"><Download size={13} /> PDF</a>
                      <a href={withAuthToken(r.json_url)} className="btn btn-sm" target="_blank" rel="noreferrer"><Download size={13} /> JSON</a>
                    </div>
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
