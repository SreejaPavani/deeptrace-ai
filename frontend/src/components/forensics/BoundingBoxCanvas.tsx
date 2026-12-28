import React from "react";
import type { RegionFinding } from "../../types/forensics";
import { formatPct } from "../../utils/formatScore";

interface Props {
  baseUrl: string;
  overlayUrl?: string;
  opacity?: number;
  regions: RegionFinding[];
  selectedRegionId: string | null;
  showBoxes: boolean;
  onSelectRegion: (id: string) => void;
}

export const BoundingBoxCanvas: React.FC<Props> = ({
  baseUrl,
  overlayUrl,
  opacity = 0.85,
  regions,
  selectedRegionId,
  showBoxes,
  onSelectRegion,
}) => (
  <div
    style={{
      position: "relative",
      width: "100%",
      borderRadius: 12,
      overflow: "hidden",
      border: "1px solid var(--border)",
      background: "#1c221f",
    }}
  >
    <img src={baseUrl} alt="Analyzed media" style={{ width: "100%", display: "block", maxHeight: 540, objectFit: "contain" }} />
    {overlayUrl && overlayUrl !== baseUrl && (
      <img
        src={overlayUrl}
        alt="Forensic heatmap overlay"
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "contain",
          opacity,
          pointerEvents: "none",
        }}
      />
    )}
    {showBoxes &&
      regions.map((r) => {
        const active = selectedRegionId === r.id;
        return (
          <button
            key={r.id}
            type="button"
            onClick={() => onSelectRegion(r.id)}
            title={`${r.label}: ${formatPct(r.score)}`}
            style={{
              position: "absolute",
              left: `${r.x * 100}%`,
              top: `${r.y * 100}%`,
              width: `${Math.max(r.width * 100, 3)}%`,
              height: `${Math.max(r.height * 100, 3)}%`,
              border: active ? "2px solid #0f766e" : "2px solid rgba(194,65,12,0.9)",
              background: active ? "rgba(15,118,110,0.2)" : "rgba(194,65,12,0.1)",
              borderRadius: 4,
              cursor: "pointer",
              padding: 0,
            }}
          >
            <span
              style={{
                position: "absolute",
                top: -20,
                left: 0,
                background: active ? "#0f766e" : "#c2410c",
                color: "#fff",
                fontSize: "0.66rem",
                fontWeight: 700,
                padding: "1px 5px",
                borderRadius: 3,
                whiteSpace: "nowrap",
              }}
            >
              {r.label} ({formatPct(r.score, 0)})
            </span>
          </button>
        );
      })}
  </div>
);
