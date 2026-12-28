import React from "react";
import { Link } from "react-router-dom";
import { ROUTES } from "../../routes/routePaths";

export const ServerErrorPage: React.FC = () => (
  <div style={{ minHeight: "70vh", display: "grid", placeItems: "center", textAlign: "center" }}>
    <div className="stack" style={{ alignItems: "center" }}>
      <h1 className="mono" style={{ fontSize: "3rem", margin: 0, color: "#ef4444" }}>500</h1>
      <p style={{ color: "var(--text-secondary)" }}>An unexpected error occurred. Please retry.</p>
      <Link to={ROUTES.home} className="btn btn-primary">Back Home</Link>
    </div>
  </div>
);
