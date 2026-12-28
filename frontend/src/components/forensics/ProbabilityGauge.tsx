import React from "react";
import { bandBadgeClass, formatPct } from "../../utils/formatScore";

interface Props {
  score: number | null;
  ciLow?: number | null;
  ciHigh?: number | null;
  band?: string | null;
  bandLabel?: string;
  color?: string;
}

export const ProbabilityGauge: React.FC<Props> = ({
  score,
  ciLow,
  ciHigh,
  band,
  bandLabel = "Inconclusive",
  color = "#64748b",
}) => {
  const s = Math.max(0, Math.min(1, score ?? 0));
  const lo = Math.max(0, Math.min(1, ciLow ?? Math.max(0, s - 0.08)));
  const hi = Math.max(0, Math.min(1, ciHigh ?? Math.min(1, s + 0.08)));

  const r = 74;
  const cx = 100;
  const cy = 94;
  const arcLen = Math.PI * r;
  const strokeDash = arcLen;
  const strokeOffset = arcLen * (1 - s);

  const ciPoint = (p: number) => {
    const angle = Math.PI * (1 - p);
    return { x: cx + r * Math.cos(angle), y: cy - r * Math.sin(angle) };
  };
  const pLo = ciPoint(lo);
  const pHi = ciPoint(hi);
  const pVal = ciPoint(s);

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <svg viewBox="0 0 200 112" width="220" height="122" aria-label="Probabilistic manipulation likelihood gauge">
        <defs>
          <linearGradient id="dtGaugeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#047857" />
            <stop offset="45%" stopColor="#b45309" />
            <stop offset="100%" stopColor="#b91c1c" />
          </linearGradient>
        </defs>
        {/* Background track */}
        <path
          d={`M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`}
          fill="none"
          stroke="rgba(148,163,184,0.18)"
          strokeWidth="12"
          strokeLinecap="round"
        />
        {/* Active arc */}
        <path
          d={`M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`}
          fill="none"
          stroke="url(#dtGaugeGrad)"
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={strokeDash}
          strokeDashoffset={strokeOffset}
        />
        {/* 95% CI highlight arc */}
        <path
          d={`M ${pLo.x} ${pLo.y} A ${r} ${r} 0 0 1 ${pHi.x} ${pHi.y}`}
          fill="none"
          stroke="#141816"
          strokeOpacity="0.6"
          strokeWidth="3"
          strokeLinecap="round"
        />
        {/* Marker dot */}
        <circle cx={pVal.x} cy={pVal.y} r="6" fill={color} stroke="#ffffff" strokeWidth="2.5" />
        {/* Center text */}
        <text x={cx} y={70} textAnchor="middle" fill="#141816" fontSize="28" fontWeight="800" fontFamily="var(--font-mono)">
          {formatPct(score)}
        </text>
        <text x={cx} y={88} textAnchor="middle" fill="#4a524d" fontSize="10" fontWeight="600">
          95% CI: {formatPct(lo, 0)}–{formatPct(hi, 0)}
        </text>
        <text x={cx - r} y={108} textAnchor="middle" fill="#64748b" fontSize="9">0%</text>
        <text x={cx + r} y={108} textAnchor="middle" fill="#64748b" fontSize="9">100%</text>
      </svg>
      <span className={bandBadgeClass(band)}>{bandLabel}</span>
    </div>
  );
};
