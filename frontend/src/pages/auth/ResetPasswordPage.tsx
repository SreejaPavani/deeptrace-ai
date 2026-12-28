import React, { useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import { ROUTES } from "../../routes/routePaths";

export const ResetPasswordPage: React.FC = () => {
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await apiRequest(ENDPOINTS.resetPassword, {
        method: "POST",
        body: JSON.stringify({ token, new_password: password }),
      });
      setStatus("Password updated successfully.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reset failed");
    }
  };

  return (
    <form className="stack" onSubmit={submit}>
      <h2 style={{ margin: 0 }}>Set New Password</h2>
      {error && <div className="alert-error">{error}</div>}
      {status && <div className="alert-success">{status}</div>}
      <div><label className="field-label">Reset Token</label><input className="input" required value={token} onChange={(e) => setToken(e.target.value)} /></div>
      <div><label className="field-label">New Password</label><input className="input" type="password" minLength={8} required value={password} onChange={(e) => setPassword(e.target.value)} /></div>
      <button type="submit" className="btn btn-primary">Update Password</button>
      <Link to={ROUTES.login} style={{ textAlign: "center", fontSize: "0.82rem" }}>Back to Sign In</Link>
    </form>
  );
};
