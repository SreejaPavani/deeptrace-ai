import React from "react";
import { Link, Outlet } from "react-router-dom";
import { ShieldAlert } from "lucide-react";
import { useAuth } from "../features/auth/AuthContext";
import { ROUTES } from "../routes/routePaths";

export const PublicLayout: React.FC = () => {
  const { user } = useAuth();
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <header className="public-nav">
        <div className="public-nav-inner">
          <Link to={ROUTES.home} className="brand">
            <img src="/favicon.svg" alt="DeepTrace AI" width={30} height={30} />
            <span>
              DeepTrace AI
              <span className="brand-sub">Media Forensics</span>
            </span>
          </Link>
          <nav className="row" style={{ gap: 20, fontSize: "0.88rem" }}>
            <Link to={ROUTES.demo} style={{ color: "var(--text-secondary)" }}>Live Demo</Link>
            <Link to={ROUTES.methodology} style={{ color: "var(--text-secondary)" }}>Methodology</Link>
            <Link to={ROUTES.limitations} style={{ color: "var(--text-secondary)" }}>Limitations</Link>
            <Link to={ROUTES.modelCards} style={{ color: "var(--text-secondary)" }}>Model Cards</Link>
            <Link to={ROUTES.contact} style={{ color: "var(--text-secondary)" }}>Contact</Link>
          </nav>
          <div className="row" style={{ gap: 8 }}>
            {user ? (
              <Link to={ROUTES.dashboard} className="btn btn-primary btn-sm">Open Workspace</Link>
            ) : (
              <>
                <Link to={ROUTES.login} className="btn btn-sm">Sign In</Link>
                <Link to={ROUTES.register} className="btn btn-primary btn-sm">Get Started</Link>
              </>
            )}
          </div>
        </div>
      </header>
      <main style={{ flex: 1 }}>
        <Outlet />
      </main>
      <footer style={{ borderTop: "1px solid var(--border)", padding: "28px 24px", background: "#efebe2", marginTop: 48 }}>
        <div className="container row-between" style={{ flexWrap: "wrap", gap: 16 }}>
          <div className="row" style={{ gap: 8, color: "var(--text-secondary)", fontSize: "0.84rem" }}>
            <ShieldAlert size={16} color="#b45309" />
            <span>DeepTrace AI is a probabilistic detection tool—not definitive proof of authenticity or forgery.</span>
          </div>
          <div className="row" style={{ gap: 16, fontSize: "0.82rem" }}>
            <Link to={ROUTES.privacy} style={{ color: "var(--text-muted)" }}>Privacy</Link>
            <Link to={ROUTES.terms} style={{ color: "var(--text-muted)" }}>Terms</Link>
            <Link to={ROUTES.modelCards} style={{ color: "var(--text-muted)" }}>Model Cards</Link>
            <span style={{ color: "var(--text-muted)" }}>© 2026 DeepTrace AI</span>
          </div>
        </div>
      </footer>
    </div>
  );
};
