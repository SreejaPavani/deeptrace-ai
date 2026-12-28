import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";

interface JobRow { id: string; title: string; media_type: string; status: string; progress_pct: number; processing_ms: number; }

export const AdminJobsPage: React.FC = () => {
  const [jobs, setJobs] = useState<JobRow[]>([]);
  const load = () => apiRequest<{ items: JobRow[] }>(ENDPOINTS.adminJobs).then((r) => setJobs(r.items));
  useEffect(() => { void load(); }, []);

  return (
    <div className="card table-wrap">
      <table className="dt-table">
        <thead><tr><th>Job ID</th><th>Title</th><th>Type</th><th>Status</th><th>Latency</th><th /></tr></thead>
        <tbody>
          {jobs.map((j) => (
            <tr key={j.id}>
              <td className="mono" style={{ fontSize: "0.78rem" }}>{j.id}</td>
              <td>{j.title}</td>
              <td><span className="badge badge-indigo">{j.media_type}</span></td>
              <td><span className="badge badge-slate">{j.status} ({j.progress_pct}%)</span></td>
              <td className="mono">{j.processing_ms} ms</td>
              <td>
                <button type="button" className="btn btn-sm" onClick={async () => { await apiRequest(`${ENDPOINTS.adminJobs}/${j.id}/retry`, { method: "POST" }); await load(); }}>
                  Retry
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
