import React, { useState } from "react";

interface Props {
  originalUrl: string;
  overlayUrl: string;
  leftLabel?: string;
  rightLabel?: string;
}

export const SplitCompareSlider: React.FC<Props> = ({
  originalUrl,
  overlayUrl,
  leftLabel = "Original",
  rightLabel = "Anomaly Overlay",
}) => {
  const [pos, setPos] = useState(50);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      <div
        style={{
          position: "relative",
          width: "100%",
          aspectRatio: "16 / 10",
          overflow: "hidden",
          borderRadius: 12,
          border: "1px solid var(--border)",
          background: "#1c221f",
          userSelect: "none",
        }}
      >
        <img
          src={overlayUrl}
          alt={rightLabel}
          style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            clipPath: `inset(0 ${100 - pos}% 0 0)`,
          }}
        >
          <img
            src={originalUrl}
            alt={leftLabel}
            style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
          />
        </div>
        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            left: `${pos}%`,
            width: 2,
            background: "#0f766e",
            boxShadow: "0 0 10px rgba(15,118,110,0.7)",
            pointerEvents: "none",
          }}
        />
        <span className="badge badge-slate" style={{ position: "absolute", top: 10, left: 10 }}>{leftLabel}</span>
        <span className="badge badge-cyan" style={{ position: "absolute", top: 10, right: 10 }}>{rightLabel}</span>
      </div>
      <div className="row" style={{ gap: 12 }}>
        <span style={{ fontSize: "0.78rem", color: "var(--text-secondary)", minWidth: 74 }}>Split: {pos}%</span>
        <input
          type="range"
          min={0}
          max={100}
          value={pos}
          onChange={(e) => setPos(Number(e.target.value))}
          style={{ flex: 1, accentColor: "#0f766e" }}
          aria-label="Compare original and anomaly overlay slider"
        />
      </div>
    </div>
  );
};
