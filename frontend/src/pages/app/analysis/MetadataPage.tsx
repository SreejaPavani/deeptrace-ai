import React, { useEffect, useState } from "react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { apiRequest } from "../../../services/apiClient";
import { formatBytes, formatLabel } from "../../../utils/formatScore";

export const MetadataPage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [meta, setMeta] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    apiRequest<Record<string, unknown>>(`/analyses/${analysis.id}/metadata`).then(setMeta).catch(() => {});
  }, [analysis.id, analysis.status]);

  if (!meta) return <div className="card row"><div className="spinner" /><span>Loading metadata...</span></div>;

  const qm = (meta.quality_metrics as Record<string, unknown>) || {};
  const warnings = (meta.media_quality_warnings as string[]) || [];
  const c2pa = Boolean(meta.c2pa_credentials_detected);

  return (
    <div className="grid-2">
      <div className="card stack">
        <h3 className="section-title" style={{ margin: 0 }}>Container &amp; Integrity Metadata</h3>
        <table className="dt-table">
          <tbody>
            {[
              ["Filename", meta.filename],
              ["Media Type", meta.media_type],
              ["Dimensions", meta.width ? `${meta.width} × ${meta.height} px` : "—"],
              ["File Size", formatBytes(meta.file_size_bytes as number)],
              ["Format / Codec", meta.format || meta.codec || "—"],
              ["Duration", meta.duration_sec ? `${meta.duration_sec}s` : "N/A (still image)"],
              ["C2PA Markers", c2pa ? "Signature markers detected" : "None found"],
              ["EXIF Tag Count", String(meta.exif_tag_count ?? 0)],
            ].map(([k, v]) => (
              <tr key={String(k)}>
                <td style={{ color: "var(--text-secondary)", fontWeight: 600 }}>{String(k)}</td>
                <td className="mono">{String(v ?? "—")}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div>
          <div className="field-label">SHA-256 Digest</div>
          <div className="mono" style={{ fontSize: "0.75rem", wordBreak: "break-all", color: "var(--accent-cyan)" }}>
            {String(meta.sha256 || "—")}
          </div>
        </div>
      </div>

      <div className="card stack">
        <h3 className="section-title" style={{ margin: 0 }}>Quality Screening Signals</h3>
        <table className="dt-table">
          <tbody>
            {Object.entries(qm).map(([k, v]) => (
              <tr key={k}>
                <td style={{ color: "var(--text-secondary)", fontWeight: 600 }}>{formatLabel(k)}</td>
                <td className="mono">{String(v)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div>
          <div className="field-label">Reliability Warnings</div>
          {warnings.length === 0 ? (
            <span className="badge badge-emerald">No major degradation flags detected</span>
          ) : (
            <div className="row" style={{ flexWrap: "wrap", gap: 6 }}>
              {warnings.map((w) => <span key={w} className="badge badge-amber">{formatLabel(w)}</span>)}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
