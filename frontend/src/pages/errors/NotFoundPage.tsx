import React from "react";
import { Link } from "react-router-dom";
import { ROUTES } from "../../routes/routePaths";

export const NotFoundPage: React.FC = () => (
  <div style={{ minHeight: "70vh", display: "grid", placeItems: "center", textAlign: "center" }}>
    <div className="stack" style={{ alignItems: "center" }}>
      <h1 className="mono" style={{ fontSize: "3rem", margin: 0, color: "var(--accent-cyan)" }}>404</h1>
      <p style={{ color: "var(--text-secondary)" }}>The requested route could not be found.</p>
      <Link to={ROUTES.home} className="btn btn-primary">Back Home</Link>
    </div>
  </div>
);
