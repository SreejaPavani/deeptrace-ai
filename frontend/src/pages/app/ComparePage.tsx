import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { AnalysisSummary } from "../../types/analysis";
import { ProbabilityGauge } from "../../components/forensics/ProbabilityGauge";
import { formatPct } from "../../utils/formatScore";

interface CompareResult {
  left: AnalysisSummary;
  right: AnalysisSummary;
  delta: { likelihood_diff: number; absolute_diff: number; same_band: boolean };
}

export const ComparePage: React.FC = () => {
  const [list, setList] = useState<AnalysisSummary[]>([]);
  const [leftId, setLeftId] = useState("");
  const [rightId, setRightId] = useState("");
  const [result, setResult] = useState<CompareResult | null>(null);

  useEffect(() => {
    apiRequest<{ items: AnalysisSummary[] }>(`${ENDPOINTS.analyses}?status=completed`).then((r) => {
      setList(r.items);
      if (r.items.length >= 2) {
        setLeftId(r.items[0].id);
        setRightId(r.items[1].id);
      }
    });
  }, []);

  const runCompare = async () => {
    if (!leftId || !rightId) return;
    const res = await apiRequest<CompareResult>(`/analyses/${leftId}/compare?with=${rightId}`);
    setResult(res);
  };

  useEffect(() => {
    if (leftId && rightId && leftId !== rightId) void runCompare();
  }, [leftId, rightId]);

  return (
    <div className="stack">
      <div>
        <h1 className="page-title">Compare Two Analyses</h1>
        <p className="page-subtitle">Inspect how compression, edits, or model profiles shift probabilistic indicator estimates.</p>
      </div>
      <div className="card grid-2">
        <div>
          <label className="field-label">Baseline Analysis (Left)</label>
          <select className="select" value={leftId} onChange={(e) => setLeftId(e.target.value)}>
            {list.map((a) => <option key={a.id} value={a.id}>{a.title} ({formatPct(a.assessment.manipulation_likelihood)})</option>)}
          </select>
        </div>
        <div>
          <label className="field-label">Comparison Analysis (Right)</label>
          <select className="select" value={rightId} onChange={(e) => setRightId(e.target.value)}>
            {list.map((a) => <option key={a.id} value={a.id}>{a.title} ({formatPct(a.assessment.manipulation_likelihood)})</option>)}
          </select>
        </div>
      </div>

      {result && (
        <>
          <div className="card row-between">
            <span>Absolute Likelihood Delta: <strong className="mono">{formatPct(result.delta.absolute_diff)}</strong></span>
            <span className={result.delta.same_band ? "badge badge-emerald" : "badge badge-amber"}>
              {result.delta.same_band ? "Same Indicator Band" : "Different Indicator Band"}
            </span>
          </div>
          <div className="grid-2">
            {[result.left, result.right].map((side) => (
              <div key={side.id} className="card stack" style={{ alignItems: "center" }}>
                <h3 style={{ margin: 0 }}>{side.title}</h3>
                <ProbabilityGauge
                  score={side.assessment.manipulation_likelihood}
                  ciLow={side.assessment.confidence_interval_95?.[0]}
                  ciHigh={side.assessment.confidence_interval_95?.[1]}
                  band={side.assessment.likelihood_band}
                  bandLabel={side.assessment.likelihood_band_label}
                  color={side.assessment.likelihood_band_color}
                />
                {side.artifacts?.fused_overlay && (
                  <img
                    src={side.artifacts.fused_overlay}
                    alt={side.title}
                    style={{ width: "100%", borderRadius: 10, border: "1px solid var(--border)" }}
                  />
                )}
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
};
