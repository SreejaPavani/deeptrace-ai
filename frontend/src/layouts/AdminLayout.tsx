import React from "react";
import { NavLink, Outlet } from "react-router-dom";
import { Activity, Cpu, FileClock, ListChecks, Users } from "lucide-react";
import { ROUTES } from "../routes/routePaths";

export const AdminLayout: React.FC = () => (
  <div className="stack">
    <div>
      <h1 className="page-title">Admin &amp; Model Operations</h1>
      <p className="page-subtitle">Monitor inference workers, active CNN/ViT model registry, audit logs, and accounts.</p>
    </div>
    <nav className="tabs" style={{ marginTop: 4 }}>
      <NavLink to={ROUTES.adminOverview} className="tab"><Activity size={15} /> Overview</NavLink>
      <NavLink to={ROUTES.adminModels} className="tab"><Cpu size={15} /> Models</NavLink>
      <NavLink to={ROUTES.adminJobs} className="tab"><ListChecks size={15} /> Jobs</NavLink>
      <NavLink to={ROUTES.adminAuditLogs} className="tab"><FileClock size={15} /> Audit Logs</NavLink>
      <NavLink to={ROUTES.adminUsers} className="tab"><Users size={15} /> Users</NavLink>
    </nav>
    <Outlet />
  </div>
);
