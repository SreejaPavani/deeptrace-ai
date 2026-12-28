import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";

interface AuditRow { id: string; actor_email: string; action: string; resource_type: string; resource_id: string | null; created_at: string; }

export const AdminAuditLogsPage: React.FC = () => {
  const [rows, setRows] = useState<AuditRow[]>([]);
  useEffect(() => { apiRequest<{ items: AuditRow[] }>(ENDPOINTS.adminAuditLogs).then((r) => setRows(r.items)); }, []);
  return (
    <div className="card table-wrap">
      <table className="dt-table">
        <thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Resource</th></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td className="mono" style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>{r.created_at?.slice(0, 19).replace("T", " ")}</td>
              <td>{r.actor_email}</td>
              <td><span className="badge badge-cyan">{r.action}</span></td>
              <td className="mono" style={{ fontSize: "0.78rem" }}>{r.resource_type}:{r.resource_id || "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
