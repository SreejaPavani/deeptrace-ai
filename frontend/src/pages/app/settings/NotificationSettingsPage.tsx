import React, { useState } from "react";
import { useAuth } from "../../../features/auth/AuthContext";
import { apiRequest } from "../../../services/apiClient";
import { ENDPOINTS } from "../../../services/endpoints";
import { SettingsTabs } from "./ProfileSettingsPage";

export const NotificationSettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [complete, setComplete] = useState(Boolean(user?.notify_on_complete ?? true));
  const [hookFail, setHookFail] = useState(Boolean(user?.notify_on_webhook_fail ?? true));
  const [msg, setMsg] = useState<string | null>(null);

  const save = async () => {
    await apiRequest(ENDPOINTS.usersMe, {
      method: "PATCH",
      body: JSON.stringify({ notify_on_complete: complete, notify_on_webhook_fail: hookFail }),
    });
    await refreshUser();
    setMsg("Notification preferences saved.");
  };

  return (
    <div style={{ maxWidth: 680 }} className="stack">
      <h1 className="page-title">Settings</h1>
      <SettingsTabs />
      <div className="card stack">
        {msg && <div className="alert-success">{msg}</div>}
        <label className="row" style={{ gap: 10 }}><input type="checkbox" checked={complete} onChange={(e) => setComplete(e.target.checked)} /> Notify when video/image analyses complete</label>
        <label className="row" style={{ gap: 10 }}><input type="checkbox" checked={hookFail} onChange={(e) => setHookFail(e.target.checked)} /> Alert on webhook delivery failures</label>
        <button type="button" className="btn btn-primary" style={{ alignSelf: "flex-end" }} onClick={save}>Save Notifications</button>
      </div>
    </div>
  );
};
