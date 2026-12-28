import React from "react";
import { Link, Outlet } from "react-router-dom";
import { ResponsibleAIDisclaimer } from "../components/forensics/ResponsibleAIDisclaimer";
import { ROUTES } from "../routes/routePaths";

export const AuthLayout: React.FC = () => (
  <div
    style={{
      minHeight: "100vh",
      display: "grid",
      placeItems: "center",
      padding: 24,
      background: "radial-gradient(circle at top, rgba(34,211,238,0.1), transparent 50%), var(--bg-canvas)",
    }}
  >
    <div style={{ width: "100%", maxWidth: 440 }} className="stack">
      <Link to={ROUTES.home} className="brand" style={{ justifyContent: "center", marginBottom: 4 }}>
        <img src="/favicon.svg" alt="DeepTrace AI" width={34} height={34} />
        <span>
          DeepTrace AI
          <span className="brand-sub">Multimodal Media Forensics</span>
        </span>
      </Link>
      <div className="card">
        <Outlet />
      </div>
      <ResponsibleAIDisclaimer compact />
    </div>
  </div>
);
