import React, { useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import { ROUTES } from "../../routes/routePaths";

export const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<{ message: string; demo_reset_token?: string }>(ENDPOINTS.forgotPassword, {
      method: "POST",
      body: JSON.stringify({ email }),
    });
    setMessage(`${res.message}${res.demo_reset_token ? ` (Demo token: ${res.demo_reset_token})` : ""}`);
  };

  return (
    <form className="stack" onSubmit={submit}>
      <h2 style={{ margin: 0 }}>Reset Password</h2>
      {message && <div className="alert-success">{message}</div>}
      <div><label className="field-label">Email</label><input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></div>
      <button type="submit" className="btn btn-primary">Send Reset Token</button>
      <div className="row-between" style={{ fontSize: "0.82rem" }}>
        <Link to={ROUTES.login}>Back to Sign In</Link>
        <Link to={ROUTES.resetPassword}>Have a token?</Link>
      </div>
    </form>
  );
};
