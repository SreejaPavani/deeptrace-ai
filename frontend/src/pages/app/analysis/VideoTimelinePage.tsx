import React, { useEffect, useState } from "react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { TimelineChart } from "../../../components/forensics/TimelineChart";
import { apiRequest } from "../../../services/apiClient";
import type { TimelinePoint } from "../../../types/forensics";
import { formatPct } from "../../../utils/formatScore";
import { formatTimecode } from "../../../utils/timecode";

export const VideoTimelinePage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [items, setItems] = useState<TimelinePoint[] | null>(null);

  useEffect(() => {
    apiRequest<{ items: TimelinePoint[] }>(`/analyses/${analysis.id}/timeline`).then((r) => setItems(r.items)).catch(() => setItems([]));
  }, [analysis.id, analysis.status]);

  if (!items) return <div className="card row"><div className="spinner" /><span>Loading video timeline...</span></div>;

  if (analysis.media_type !== "video" || items.length === 0) {
    return (
      <div className="card">
        <h3 className="section-title" style={{ margin: "0 0 6px" }}>Frame Timeline</h3>
        <p style={{ margin: 0, color: "var(--text-secondary)" }}>
          Per-frame anomaly timelines apply to uploaded video clips. Inspect <strong>Visual Forensics</strong> for still-image spatial and spectral maps.
        </p>
      </div>
    );
  }

  return (
    <div className="stack">
      <div className="card stack">
        <h3 className="section-title" style={{ margin: 0 }}>Video Frame-by-Frame Anomaly Timeline</h3>
        <TimelineChart items={items} />
      </div>
      <div className="card table-wrap">
        <table className="dt-table">
          <thead>
            <tr><th>Frame</th><th>Timestamp</th><th>Raw Score</th><th>Smoothed</th><th>CNN</th><th>ViT</th><th>Temp Δ</th><th>Flag</th></tr>
          </thead>
          <tbody>
            {items.map((pt) => (
              <tr key={pt.frame_index}>
                <td className="mono">#{pt.frame_index}</td>
                <td className="mono">{formatTimecode(pt.timestamp_sec)}</td>
                <td className="mono">{formatPct(pt.score)}</td>
                <td className="mono">{formatPct(pt.smoothed_score)}</td>
                <td className="mono">{formatPct(pt.cnn_score)}</td>
                <td className="mono">{formatPct(pt.vit_score)}</td>
                <td className="mono">{pt.temporal_diff.toFixed(3)}</td>
                <td>{pt.flagged ? <span className="badge badge-red">Flagged</span> : <span className="badge badge-slate">Normal</span>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
