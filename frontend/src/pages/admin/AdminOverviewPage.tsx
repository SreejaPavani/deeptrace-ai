import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";

export const AdminOverviewPage: React.FC = () => {
  const [m, setM] = useState<Record<string, unknown> | null>(null);
  useEffect(() => { apiRequest<Record<string, unknown>>(ENDPOINTS.adminMetrics).then(setM).catch(() => {}); }, []);
  if (!m) return <div className="spinner" />;
  return (
    <div className="grid-4">
      {[
        ["Total Analyses", m.total_analyses],
        ["Completed", m.completed_analyses],
        ["Avg Latency", `${m.avg_processing_ms} ms`],
        ["Total Reports", m.total_reports],
        ["Users", m.total_users],
        ["Queued Jobs", m.queued_analyses],
        ["Failed Jobs", m.failed_analyses],
        ["Queue Mode", m.queue_mode],
      ].map(([k, v]) => (
        <div key={String(k)} className="card">
          <div style={{ fontSize: "0.78rem", color: "var(--text-secondary)" }}>{String(k)}</div>
          <div className="mono" style={{ fontSize: "1.45rem", fontWeight: 800, marginTop: 6 }}>{String(v ?? "—")}</div>
        </div>
      ))}
    </div>
  );
};
