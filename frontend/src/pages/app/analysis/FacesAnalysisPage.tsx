import React, { useEffect, useState } from "react";
import { useAnalysisContext } from "../../../layouts/AnalysisLayout";
import { FaceInconsistencyCard } from "../../../components/forensics/FaceInconsistencyCard";
import { apiRequest } from "../../../services/apiClient";
import type { FaceArtifact } from "../../../types/forensics";

export const FacesAnalysisPage: React.FC = () => {
  const { analysis } = useAnalysisContext();
  const [faces, setFaces] = useState<FaceArtifact[] | null>(null);

  useEffect(() => {
    apiRequest<{ items: FaceArtifact[] }>(`/analyses/${analysis.id}/faces`).then((r) => setFaces(r.items)).catch(() => setFaces([]));
  }, [analysis.id, analysis.status]);

  if (!faces) return <div className="card row"><div className="spinner" /><span>Loading face artifact data...</span></div>;

  return (
    <div className="stack">
      <div className="card">
        <h3 className="section-title" style={{ margin: "0 0 6px" }}>Detected Faces &amp; Facial Consistency ({faces.length})</h3>
        <p style={{ margin: 0, fontSize: "0.86rem", color: "var(--text-secondary)" }}>
          Evaluates bilateral illumination symmetry, face-vs-background sharpness ratio, Lab color-temperature shift, eye-zone contrast, and temporal drift.
        </p>
      </div>
      {faces.length === 0 ? (
        <div className="card"><p style={{ margin: 0, color: "var(--text-secondary)" }}>No frontal faces exceeded detection thresholds in this media asset. Full-frame spatial, ViT, ELA, and FFT analyses were still executed.</p></div>
      ) : (
        <div className="grid-2">
          {faces.map((f) => <FaceInconsistencyCard key={f.id} face={f} />)}
        </div>
      )}
    </div>
  );
};
