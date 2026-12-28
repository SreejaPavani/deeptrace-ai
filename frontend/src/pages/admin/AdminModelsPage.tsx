import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";

interface ModelRow {
  id: string;
  name: string;
  version: string;
  status: string;
  runtime_mode: string;
  weight: number;
  calibration_threshold: number;
}

export const AdminModelsPage: React.FC = () => {
  const [items, setItems] = useState<ModelRow[]>([]);
  const load = () => apiRequest<{ items: ModelRow[] }>(ENDPOINTS.adminModels).then((r) => setItems(r.items));
  useEffect(() => { void load(); }, []);

  const toggleStatus = async (m: ModelRow) => {
    const next = m.status === "active" ? "paused" : "active";
    await apiRequest(`${ENDPOINTS.adminModels}/${m.id}`, { method: "PATCH", body: JSON.stringify({ status: next }) });
    await load();
  };

  return (
    <div className="card table-wrap">
      <table className="dt-table">
        <thead><tr><th>Model</th><th>Version</th><th>Runtime</th><th>Weight</th><th>Status</th><th /></tr></thead>
        <tbody>
          {items.map((m) => (
            <tr key={m.id}>
              <td><strong>{m.name}</strong><div className="mono" style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>{m.id}</div></td>
              <td className="mono">{m.version}</td>
              <td><span className="badge badge-indigo">{m.runtime_mode}</span></td>
              <td className="mono">{(m.weight * 100).toFixed(0)}%</td>
              <td><span className={m.status === "active" ? "badge badge-emerald" : "badge badge-amber"}>{m.status}</span></td>
              <td><button type="button" className="btn btn-sm" onClick={() => toggleStatus(m)}>{m.status === "active" ? "Pause" : "Activate"}</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
