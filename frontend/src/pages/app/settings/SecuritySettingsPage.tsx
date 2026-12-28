import React, { useState } from "react";
import { useAuth } from "../../../features/auth/AuthContext";
import { apiRequest } from "../../../services/apiClient";
import { ENDPOINTS } from "../../../services/endpoints";
import { SettingsTabs } from "./ProfileSettingsPage";

export const SecuritySettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [mfa, setMfa] = useState(Boolean(user?.mfa_enabled));
  const [msg, setMsg] = useState<string | null>(null);

  const save = async () => {
    await apiRequest(ENDPOINTS.usersMe, { method: "PATCH", body: JSON.stringify({ mfa_enabled: mfa }) });
    await refreshUser();
    setMsg("Security preferences saved.");
  };

  return (
    <div style={{ maxWidth: 680 }} className="stack">
      <h1 className="page-title">Settings</h1>
      <SettingsTabs />
      <div className="card stack">
        {msg && <div className="alert-success">{msg}</div>}
        <label className="row" style={{ gap: 10, cursor: "pointer" }}>
          <input type="checkbox" checked={mfa} onChange={(e) => setMfa(e.target.checked)} />
          <span>Require Multi-Factor Authentication (MFA) for analyst logins</span>
        </label>
        <button type="button" className="btn btn-primary" style={{ alignSelf: "flex-end" }} onClick={save}>Save Security Settings</button>
      </div>
    </div>
  );
};
