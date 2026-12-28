import React, { useState } from "react";
import { NavLink } from "react-router-dom";
import { useAuth } from "../../../features/auth/AuthContext";
import { apiRequest } from "../../../services/apiClient";
import { ENDPOINTS } from "../../../services/endpoints";
import { ROUTES } from "../../../routes/routePaths";

export const SettingsTabs: React.FC = () => (
  <nav className="tabs" style={{ marginTop: 4 }}>
    <NavLink to={ROUTES.settingsProfile} className="tab">Profile</NavLink>
    <NavLink to={ROUTES.settingsSecurity} className="tab">Security</NavLink>
    <NavLink to={ROUTES.settingsRetention} className="tab">Data Retention</NavLink>
    <NavLink to={ROUTES.settingsNotifications} className="tab">Notifications</NavLink>
  </nav>
);

export const ProfileSettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [org, setOrg] = useState(user?.organization || "");
  const [msg, setMsg] = useState<string | null>(null);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest(ENDPOINTS.usersMe, { method: "PATCH", body: JSON.stringify({ full_name: fullName, organization: org }) });
    await refreshUser();
    setMsg("Profile updated.");
  };

  return (
    <div style={{ maxWidth: 680 }} className="stack">
      <h1 className="page-title">Settings</h1>
      <SettingsTabs />
      <form className="card stack" onSubmit={save}>
        {msg && <div className="alert-success">{msg}</div>}
        <div><label className="field-label">Full Name</label><input className="input" value={fullName} onChange={(e) => setFullName(e.target.value)} /></div>
        <div><label className="field-label">Organization</label><input className="input" value={org} onChange={(e) => setOrg(e.target.value)} /></div>
        <div><label className="field-label">Email</label><input className="input" value={user?.email || ""} disabled /></div>
        <button type="submit" className="btn btn-primary" style={{ alignSelf: "flex-end" }}>Save Changes</button>
      </form>
    </div>
  );
};
