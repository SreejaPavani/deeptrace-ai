import React, { useCallback, useEffect, useState } from "react";
import { Link, NavLink, Outlet, useNavigate, useOutletContext, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Cpu,
  Eye,
  FileSearch,
  FileText,
  Film,
  Info,
  RefreshCw,
  ScanFace,
  Trash2,
} from "lucide-react";
import { apiRequest } from "../services/apiClient";
import { subscribeAnalysisEvents } from "../services/wsClient";
import type { AnalysisSummary } from "../types/analysis";
import { bandBadgeClass, formatPct } from "../utils/formatScore";
import { ROUTES } from "../routes/routePaths";

export interface AnalysisOutletContext {
  analysis: AnalysisSummary;
  reload: () => Promise<void>;
}

export function useAnalysisContext(): AnalysisOutletContext {
  return useOutletContext<AnalysisOutletContext>();
}

export const AnalysisLayout: React.FC = () => {
  const { analysisId = "" } = useParams();
  const navigate = useNavigate();
  const [analysis, setAnalysis] = useState<AnalysisSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const reload = useCallback(async () => {
    try {
      const data = await apiRequest<AnalysisSummary>(`/analyses/${analysisId}`);
      setAnalysis(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load analysis");
    }
  }, [analysisId]);

  useEffect(() => {
    void reload();
  }, [reload]);

  useEffect(() => {
    if (!analysis || analysis.status === "completed" || analysis.status === "failed") return;
    const unsubscribe = subscribeAnalysisEvents(analysisId, (evt) => {
      setAnalysis((prev) =>
        prev
          ? {
              ...prev,
              status: evt.status ?? prev.status,
              progress_pct: evt.progress_pct ?? prev.progress_pct,
              status_message: evt.message ?? prev.status_message,
            }
          : prev,
      );
      if (evt.status === "completed" || evt.status === "failed") {
        void reload();
      }
    });
    const timer = window.setInterval(() => void reload(), 2500);
    return () => {
      unsubscribe();
      window.clearInterval(timer);
    };
  }, [analysis?.status, analysisId, reload]);

  const handleReanalyze = async () => {
    setBusy(true);
    try {
      await apiRequest(`/analyses/${analysisId}/reanalyze`, {
        method: "POST",
        body: JSON.stringify({ model_profile: analysis?.model_profile || "balanced" }),
      });
      await reload();
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Delete this forensic analysis and all derived heatmaps?")) return;
    await apiRequest(`/analyses/${analysisId}`, { method: "DELETE" });
    navigate(ROUTES.analyses);
  };

  if (error) return <div className="alert-error">{error}</div>;
  if (!analysis) {
    return (
      <div className="card row" style={{ justifyContent: "center", padding: 48 }}>
        <div className="spinner" /><span>Loading forensic workspace...</span>
      </div>
    );
  }

  const isRunning = analysis.status !== "completed" && analysis.status !== "failed";

  return (
    <div className="stack" style={{ gap: 0 }}>
      <div className="row-between" style={{ flexWrap: "wrap", gap: 12 }}>
        <div>
          <Link to={ROUTES.analyses} className="row" style={{ gap: 6, fontSize: "0.8rem", color: "var(--text-muted)", marginBottom: 6 }}>
            <ArrowLeft size={14} /> Back to Analyses
          </Link>
          <div className="row" style={{ flexWrap: "wrap", gap: 10 }}>
            <h1 className="page-title" style={{ margin: 0 }}>{analysis.title}</h1>
            <span className="badge badge-indigo">{analysis.media_type.toUpperCase()}</span>
            {analysis.status === "completed" && (
              <span className={bandBadgeClass(analysis.assessment.likelihood_band)}>
                {analysis.assessment.likelihood_band_label} · {formatPct(analysis.assessment.manipulation_likelihood)}
              </span>
            )}
          </div>
          <div className="mono" style={{ fontSize: "0.75rem", color: "var(--text-muted)", marginTop: 4 }}>
            ID: {analysis.id} · Runtime: {analysis.runtime_mode} · {analysis.processing_ms} ms
          </div>
        </div>
        <div className="row" style={{ gap: 8 }}>
          <button type="button" className="btn btn-sm" onClick={handleReanalyze} disabled={busy || isRunning}>
            <RefreshCw size={14} /> Re-analyze
          </button>
          <button type="button" className="btn btn-danger btn-sm" onClick={handleDelete}>
            <Trash2 size={14} /> Delete
          </button>
        </div>
      </div>

      {isRunning && (
        <div className="card" style={{ marginTop: 18 }}>
          <div className="row-between" style={{ marginBottom: 10 }}>
            <div className="row" style={{ gap: 10 }}>
              <div className="spinner" />
              <strong>Pipeline stage: {analysis.status}</strong>
            </div>
            <span className="mono" style={{ color: "var(--accent-cyan)" }}>{analysis.progress_pct}%</span>
          </div>
          <div className="progress-track">
            <div className="progress-fill" style={{ width: `${analysis.progress_pct}%` }} />
          </div>
          <p style={{ margin: "10px 0 0", fontSize: "0.84rem", color: "var(--text-secondary)" }}>
            {analysis.status_message}
          </p>
        </div>
      )}

      {analysis.status === "failed" && (
        <div className="alert-error" style={{ marginTop: 18 }}>
          Analysis failed: {analysis.error_message || "Unknown processing error."}
        </div>
      )}

      <nav className="tabs">
        <NavLink to="overview" className="tab"><Info size={15} /> Overview</NavLink>
        <NavLink to="visual-forensics" className="tab"><Eye size={15} /> Visual Forensics</NavLink>
        <NavLink to="faces" className="tab"><ScanFace size={15} /> Faces</NavLink>
        <NavLink to="timeline" className="tab"><Film size={15} /> Timeline</NavLink>
        <NavLink to="metadata" className="tab"><FileSearch size={15} /> Metadata</NavLink>
        <NavLink to="models" className="tab"><Cpu size={15} /> Models</NavLink>
        <NavLink to="report" className="tab"><FileText size={15} /> Report</NavLink>
      </nav>

      <Outlet context={{ analysis, reload }} />
    </div>
  );
};
