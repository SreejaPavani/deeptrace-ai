import React, { useState } from "react";
import type { TimelinePoint } from "../../types/forensics";
import { formatPct } from "../../utils/formatScore";
import { formatTimecode } from "../../utils/timecode";

export const TimelineChart: React.FC<{ items: TimelinePoint[] }> = ({ items }) => {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);
  if (!items.length) return null;

  const W = 760;
  const H = 220;
  const pad = { l: 42, r: 18, t: 18, b: 32 };
  const innerW = W - pad.l - pad.r;
  const innerH = H - pad.t - pad.b;

  const xAt = (i: number) => pad.l + (items.length === 1 ? innerW / 2 : (i / (items.length - 1)) * innerW);
  const yAt = (v: number) => pad.t + (1 - Math.max(0, Math.min(1, v))) * innerH;

  const line = (key: "smoothed_score" | "cnn_score" | "vit_score") =>
    items.map((pt, i) => `${i === 0 ? "M" : "L"} ${xAt(i).toFixed(1)} ${yAt(pt[key]).toFixed(1)}`).join(" ");

  const active = hoverIdx !== null ? items[hoverIdx] : null;

  return (
    <div className="stack" style={{ gap: 10 }}>
      <div style={{ overflowX: "auto" }}>
        <svg viewBox={`0 0 ${W} ${H}`} width="100%" style={{ minWidth: 520, display: "block" }}>
          {[0, 0.25, 0.5, 0.75, 1].map((tick) => (
            <g key={tick}>
              <line x1={pad.l} x2={W - pad.r} y1={yAt(tick)} y2={yAt(tick)} stroke="rgba(148,163,184,0.12)" strokeDasharray="3 4" />
              <text x={pad.l - 8} y={yAt(tick) + 4} textAnchor="end" fill="#64748b" fontSize="10" fontFamily="var(--font-mono)">
                {Math.round(tick * 100)}%
              </text>
            </g>
          ))}
          <line x1={pad.l} x2={W - pad.r} y1={yAt(0.6)} y2={yAt(0.6)} stroke="rgba(194,65,12,0.5)" strokeDasharray="6 4" />
          <path d={line("cnn_score")} fill="none" stroke="rgba(15,118,110,0.62)" strokeWidth="1.6" />
          <path d={line("vit_score")} fill="none" stroke="rgba(180,83,9,0.6)" strokeWidth="1.6" />
          <path d={line("smoothed_score")} fill="none" stroke="#141816" strokeWidth="2.8" />
          {items.map((pt, i) => (
            <g key={pt.frame_index}>
              <circle
                cx={xAt(i)}
                cy={yAt(pt.score)}
                r={hoverIdx === i ? 6 : pt.flagged ? 4.5 : 3}
                fill={pt.flagged ? "#b91c1c" : "#0f766e"}
                stroke="#ffffff"
                strokeWidth="1.5"
                style={{ cursor: "pointer" }}
                onMouseEnter={() => setHoverIdx(i)}
              />
              <rect
                x={xAt(i) - 14}
                y={pad.t}
                width={28}
                height={innerH}
                fill="transparent"
                onMouseEnter={() => setHoverIdx(i)}
              />
            </g>
          ))}
          <text x={pad.l} y={H - 8} fill="#64748b" fontSize="10">{formatTimecode(items[0].timestamp_sec)}</text>
          <text x={W - pad.r} y={H - 8} textAnchor="end" fill="#64748b" fontSize="10">{formatTimecode(items[items.length - 1].timestamp_sec)}</text>
        </svg>
      </div>
      <div className="row-between" style={{ flexWrap: "wrap", fontSize: "0.8rem", color: "var(--text-secondary)" }}>
        <div className="row" style={{ gap: 14 }}>
          <span><strong style={{ color: "#141816" }}>—</strong> Smoothed Ensemble</span>
          <span><strong style={{ color: "#0f766e" }}>—</strong> CNN Spatial</span>
          <span><strong style={{ color: "#b45309" }}>—</strong> ViT Patch</span>
          <span><strong style={{ color: "#b91c1c" }}>●</strong> Flagged Frame</span>
        </div>
        {active && (
          <span className="mono" style={{ color: "var(--text-primary)" }}>
            Frame #{active.frame_index} ({formatTimecode(active.timestamp_sec)}) — Raw {formatPct(active.score)} · Smoothed {formatPct(active.smoothed_score)} · Δ{active.temporal_diff.toFixed(3)}
          </span>
        )}
      </div>
    </div>
  );
};
