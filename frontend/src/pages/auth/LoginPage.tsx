import React, { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../../features/auth/AuthContext";
import { ROUTES } from "../../routes/routePaths";

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as { from?: string } | null)?.from || ROUTES.dashboard;

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(email, password);
      navigate(from, { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setBusy(false);
    }
  };

  const useDemo = () => {
    setEmail("analyst@deeptrace.ai");
    setPassword("DeepTrace!2026");
  };

  return (
    <form className="stack" onSubmit={submit}>
      <div>
        <h2 style={{ margin: "0 0 4px" }}>Sign In</h2>
        <p style={{ margin: 0, fontSize: "0.85rem", color: "var(--text-secondary)" }}>Access your DeepTrace AI forensics workspace.</p>
      </div>
      {error && <div className="alert-error">{error}</div>}
      <div>
        <label className="field-label">Email</label>
        <input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="analyst@deeptrace.ai" />
      </div>
      <div>
        <label className="field-label">Password</label>
        <input className="input" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" />
      </div>
      <button type="submit" className="btn btn-primary" disabled={busy}>{busy ? "Signing in..." : "Sign In"}</button>
      <button type="button" className="btn btn-sm" onClick={useDemo}>Fill Demo Admin Credentials</button>
      <div className="row-between" style={{ fontSize: "0.82rem" }}>
        <Link to={ROUTES.forgotPassword}>Forgot password?</Link>
        <Link to={ROUTES.register}>Create account</Link>
      </div>
    </form>
  );
};
