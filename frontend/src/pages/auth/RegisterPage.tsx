import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../features/auth/AuthContext";
import { ROUTES } from "../../routes/routePaths";

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [organization, setOrganization] = useState("Independent Forensics");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await register({ full_name: fullName, organization, email, password });
      navigate(ROUTES.dashboard, { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="stack" onSubmit={submit}>
      <h2 style={{ margin: 0 }}>Create Account</h2>
      {error && <div className="alert-error">{error}</div>}
      <div><label className="field-label">Full Name</label><input className="input" required value={fullName} onChange={(e) => setFullName(e.target.value)} /></div>
      <div><label className="field-label">Organization</label><input className="input" value={organization} onChange={(e) => setOrganization(e.target.value)} /></div>
      <div><label className="field-label">Email</label><input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></div>
      <div><label className="field-label">Password (min 8 chars)</label><input className="input" type="password" minLength={8} required value={password} onChange={(e) => setPassword(e.target.value)} /></div>
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? "Creating..." : "Create Account"}</button>
      <div style={{ textAlign: "center", fontSize: "0.82rem" }}>
        Already have an account? <Link to={ROUTES.login}>Sign in</Link>
      </div>
    </form>
  );
};
