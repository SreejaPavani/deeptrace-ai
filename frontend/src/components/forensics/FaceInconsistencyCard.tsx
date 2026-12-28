import React from "react";
import type { FaceArtifact } from "../../types/forensics";
import { formatPct } from "../../utils/formatScore";

const MetricRow: React.FC<{ label: string; value: number; display?: string; warn?: boolean }> = ({
  label,
  value,
  display,
  warn,
}) => (
  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
    <div className="row-between" style={{ fontSize: "0.78rem" }}>
      <span style={{ color: "var(--text-secondary)" }}>{label}</span>
      <span className="mono" style={{ color: warn ? "#fca5a5" : "var(--text-primary)", fontWeight: 600 }}>
        {display ?? formatPct(value)}
      </span>
    </div>
    <div className="progress-track" style={{ height: 6 }}>
      <div
        className="progress-fill"
        style={{
          width: `${Math.max(4, Math.min(100, value * 100))}%`,
          background: warn ? "linear-gradient(90deg,#f59e0b,#ef4444)" : undefined,
        }}
      />
    </div>
  </div>
);

export const FaceInconsistencyCard: React.FC<{ face: FaceArtifact }> = ({ face }) => (
  <div className="card-elevated stack" style={{ gap: 14 }}>
    <div className="row" style={{ alignItems: "flex-start", gap: 14 }}>
      {face.crop_url ? (
        <img
          src={face.crop_url}
          alt={`Detected face #${face.face_index + 1}`}
          style={{
            width: 84,
            height: 84,
            borderRadius: 10,
            objectFit: "cover",
            border: "1px solid var(--border-strong)",
            flexShrink: 0,
          }}
        />
      ) : (
        <div style={{ width: 84, height: 84, borderRadius: 10, background: "#efebe2", display: "grid", placeItems: "center", fontSize: "0.72rem", color: "var(--text-muted)" }}>
          No Crop
        </div>
      )}
      <div style={{ flex: 1 }}>
        <div className="row-between">
          <strong>Face #{face.face_index + 1}</strong>
          <span className={face.manipulation_score >= 0.6 ? "badge badge-red" : face.manipulation_score >= 0.4 ? "badge badge-amber" : "badge badge-emerald"}>
            Score: {formatPct(face.manipulation_score)}
          </span>
        </div>
        <p style={{ margin: "6px 0 0", fontSize: "0.82rem", color: "var(--text-secondary)" }}>{face.notes}</p>
        {face.blink_anomaly_flag && (
          <span className="badge badge-amber" style={{ marginTop: 8 }}>Low Eye-Zone Contrast Flag</span>
        )}
      </div>
    </div>

    <div className="grid-2" style={{ gap: 12 }}>
      <MetricRow label="Bilateral Symmetry" value={face.symmetry_score} />
      <MetricRow label="Color Mismatch vs BG" value={face.color_mismatch_score} warn={face.color_mismatch_score > 0.42} />
      <MetricRow
        label="Face/BG Sharpness Ratio"
        value={Math.min(1, face.sharpness_ratio / 3)}
        display={`${face.sharpness_ratio.toFixed(2)}×`}
        warn={face.sharpness_ratio > 1.9 || face.sharpness_ratio < 0.48}
      />
      <MetricRow label="Temporal Landmark Drift" value={face.landmark_drift} warn={face.landmark_drift > 0.4} />
    </div>
  </div>
);
