import React from "react";
import { Link } from "react-router-dom";
import { CheckCircle2 } from "lucide-react";
import { ROUTES } from "../../routes/routePaths";

export const VerifyEmailPage: React.FC = () => (
  <div className="stack" style={{ textAlign: "center", alignItems: "center" }}>
    <CheckCircle2 size={36} color="#10b981" />
    <h2 style={{ margin: 0 }}>Email Verified</h2>
    <p style={{ margin: 0, fontSize: "0.88rem", color: "var(--text-secondary)" }}>
      Your DeepTrace AI account is active and ready for media analysis.
    </p>
    <Link to={ROUTES.dashboard} className="btn btn-primary">Go to Dashboard</Link>
  </div>
);
