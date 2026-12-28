import React, { useState } from "react";
import { useAuth } from "../../../features/auth/AuthContext";
import { apiRequest } from "../../../services/apiClient";
import { ENDPOINTS } from "../../../services/endpoints";
import { SettingsTabs } from "./ProfileSettingsPage";

export const RetentionSettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [days, setDays] = useState(user?.retention_days || 30);
  const [msg, setMsg] = useState<string | null>(null);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest(ENDPOINTS.usersRetention, { method: "PATCH", body: JSON.stringify({ retention_days: days }) });
    await refreshUser();
    setMsg(`Auto-retention policy updated to ${days} days.`);
  };

  return (
    <div style={{ maxWidth: 680 }} className="stack">
      <h1 className="page-title">Settings</h1>
      <SettingsTabs />
      <form className="card stack" onSubmit={save}>
        {msg && <div className="alert-success">{msg}</div>}
        <div>
          <label className="field-label">Auto-Delete Uploaded Media After (days)</label>
          <input className="input" type="number" min={1} max={365} value={days} onChange={(e) => setDays(Number(e.target.value))} />
          <p style={{ margin: "6px 0 0", fontSize: "0.8rem", color: "var(--text-muted)" }}>
            Expired media and derived artifacts are removed by the purge worker task.
          </p>
        </div>
        <button type="submit" className="btn btn-primary" style={{ alignSelf: "flex-end" }}>Update Retention Policy</button>
      </form>
    </div>
  );
};
