import React, { useState } from "react";
import type { RegionFinding } from "../../types/forensics";
import { BoundingBoxCanvas } from "./BoundingBoxCanvas";
import { SplitCompareSlider } from "./SplitCompareSlider";

interface Props {
  overlays: Record<string, string>;
  regions: RegionFinding[];
}

const LAYERS = [
  { key: "fused_overlay", label: "Fused Anomaly" },
  { key: "gradcam_overlay", label: "Grad-CAM (CNN)" },
  { key: "attention_overlay", label: "Attention (ViT)" },
  { key: "ela_map", label: "ELA Residual" },
  { key: "fft_spectrum", label: "FFT Spectrum" },
  { key: "original", label: "Original" },
];

export const HeatmapViewer: React.FC<Props> = ({ overlays, regions }) => {
  const [layer, setLayer] = useState("fused_overlay");
  const [opacity, setOpacity] = useState(0.92);
  const [showBoxes, setShowBoxes] = useState(true);
  const [splitMode, setSplitMode] = useState(false);
  const [selectedId, setSelectedId] = useState<string | null>(regions[0]?.id ?? null);

  const original = overlays.original || "";
  const activeUrl = overlays[layer] || original;
  const isStandalone = layer === "ela_map" || layer === "fft_spectrum";

  return (
    <div className="stack">
      <div className="row-between" style={{ flexWrap: "wrap", gap: 10 }}>
        <div className="row" style={{ flexWrap: "wrap", gap: 6 }}>
          {LAYERS.map((l) => (
            <button
              key={l.key}
              type="button"
              className={`btn btn-sm ${layer === l.key ? "btn-primary" : ""}`}
              onClick={() => setLayer(l.key)}
              disabled={!overlays[l.key]}
            >
              {l.label}
            </button>
          ))}
        </div>
        <div className="row" style={{ gap: 10 }}>
          <label className="row" style={{ gap: 6, fontSize: "0.82rem", color: "var(--text-secondary)", cursor: "pointer" }}>
            <input type="checkbox" checked={showBoxes} onChange={(e) => setShowBoxes(e.target.checked)} />
            ROI Boxes
          </label>
          <button
            type="button"
            className={`btn btn-sm ${splitMode ? "btn-primary" : ""}`}
            onClick={() => setSplitMode((v) => !v)}
            disabled={isStandalone || layer === "original"}
          >
            {splitMode ? "Exit Split Compare" : "Split Compare"}
          </button>
        </div>
      </div>

      {!splitMode && !isStandalone && layer !== "original" && (
        <div className="row" style={{ gap: 12 }}>
          <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)", minWidth: 112 }}>
            Overlay opacity: {Math.round(opacity * 100)}%
          </span>
          <input
            type="range"
            min={0.1}
            max={1}
            step={0.05}
            value={opacity}
            onChange={(e) => setOpacity(Number(e.target.value))}
            style={{ flex: 1, maxWidth: 280, accentColor: "#0f766e" }}
          />
        </div>
      )}

      {splitMode && !isStandalone ? (
        <SplitCompareSlider
          originalUrl={original}
          overlayUrl={activeUrl}
          leftLabel="Original"
          rightLabel={LAYERS.find((x) => x.key === layer)?.label || "Overlay"}
        />
      ) : (
        <BoundingBoxCanvas
          baseUrl={isStandalone ? activeUrl : original}
          overlayUrl={isStandalone || layer === "original" ? undefined : activeUrl}
          opacity={opacity}
          regions={isStandalone ? [] : regions}
          selectedRegionId={selectedId}
          showBoxes={showBoxes && !isStandalone}
          onSelectRegion={setSelectedId}
        />
      )}
    </div>
  );
};
