import React from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Activity,
  FileText,
  GitCompare,
  History,
  KeyRound,
  Layers,
  LayoutDashboard,
  LogOut,
  Settings,
  Shield,
  UploadCloud,
  Users,
} from "lucide-react";
import { useAuth } from "../features/auth/AuthContext";
import { ResponsibleAIDisclaimer } from "../components/forensics/ResponsibleAIDisclaimer";
import { ROUTES } from "../routes/routePaths";

export const AppLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate(ROUTES.login);
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link to={ROUTES.dashboard} className="brand" style={{ padding: "4px 6px 14px" }}>
          <img src="/favicon.svg" alt="DeepTrace AI" width={28} height={28} />
          <span>
            DeepTrace AI
            <span className="brand-sub">Media Forensics</span>
          </span>
        </Link>

        <div className="nav-group-label">Forensics</div>
        <NavLink to={ROUTES.dashboard} className="nav-link"><LayoutDashboard size={17} /> Dashboard</NavLink>
        <NavLink to={ROUTES.upload} className="nav-link"><UploadCloud size={17} /> Upload Media</NavLink>
        <NavLink to={ROUTES.batch} className="nav-link"><Layers size={17} /> Batch Triage</NavLink>
        <NavLink to={ROUTES.analyses} className="nav-link"><History size={17} /> Analyses</NavLink>
        <NavLink to={ROUTES.compare} className="nav-link"><GitCompare size={17} /> Compare</NavLink>
        <NavLink to={ROUTES.reports} className="nav-link"><FileText size={17} /> Reports Archive</NavLink>

        <div className="nav-group-label">Workspace</div>
        <NavLink to={ROUTES.apiKeys} className="nav-link"><KeyRound size={17} /> API Keys &amp; Hooks</NavLink>
        <NavLink to={ROUTES.settingsProfile} className="nav-link"><Settings size={17} /> Settings</NavLink>

        {user?.role === "admin" && (
          <>
            <div className="nav-group-label">Model Ops</div>
            <NavLink to={ROUTES.adminOverview} className="nav-link"><Activity size={17} /> Admin Overview</NavLink>
            <NavLink to={ROUTES.adminModels} className="nav-link"><Shield size={17} /> Model Registry</NavLink>
            <NavLink to={ROUTES.adminUsers} className="nav-link"><Users size={17} /> Users</NavLink>
          </>
        )}

        <div style={{ marginTop: "auto", paddingTop: 18, borderTop: "1px solid var(--border)" }}>
          <div style={{ fontSize: "0.82rem", fontWeight: 600 }}>{user?.full_name}</div>
          <div className="user-meta-email" style={{ fontSize: "0.74rem", marginBottom: 10 }}>{user?.email}</div>
          <button type="button" onClick={handleLogout} className="btn btn-sm" style={{ width: "100%" }}>
            <LogOut size={14} /> Sign Out
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="app-topbar">
          <div className="row" style={{ gap: 10 }}>
            <span className="badge badge-cyan">Probabilistic Mode</span>
            <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
              PyTorch + OpenCV Ensemble
            </span>
          </div>
          <div className="row" style={{ gap: 10 }}>
            <Link to={ROUTES.modelCards} className="btn btn-sm">Model Cards</Link>
            <Link to={ROUTES.upload} className="btn btn-primary btn-sm"><UploadCloud size={15} /> New Analysis</Link>
          </div>
        </header>

        <main className="app-content">
          <div style={{ marginBottom: 18 }}>
            <ResponsibleAIDisclaimer compact />
          </div>
          <Outlet />
        </main>
      </div>
    </div>
  );
};
