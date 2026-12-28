import React from "react";
import { Link } from "react-router-dom";
import { ROUTES } from "../../routes/routePaths";

export const ForbiddenPage: React.FC = () => (
  <div style={{ minHeight: "70vh", display: "grid", placeItems: "center", textAlign: "center" }}>
    <div className="stack" style={{ alignItems: "center" }}>
      <h1 className="mono" style={{ fontSize: "3rem", margin: 0, color: "#f59e0b" }}>403</h1>
      <p style={{ color: "var(--text-secondary)" }}>You do not have permission to view this page.</p>
      <Link to={ROUTES.dashboard} className="btn btn-primary">Return to Dashboard</Link>
    </div>
  </div>
);
