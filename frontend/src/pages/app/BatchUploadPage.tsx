import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Layers } from "lucide-react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { MediaAsset } from "../../types/media";
import { validateMediaFile } from "../../utils/fileValidation";
import { formatBytes } from "../../utils/formatScore";
import { ROUTES } from "../../routes/routePaths";

export const BatchUploadPage: React.FC = () => {
  const navigate = useNavigate();
  const [files, setFiles] = useState<File[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);

  const onSelect = (list: FileList | null) => {
    setError(null);
    if (!list) return;
    const valid: File[] = [];
    for (const f of Array.from(list).slice(0, 10)) {
      const check = validateMediaFile(f);
      if (!check.ok) {
        setError(`${f.name}: ${check.error}`);
        continue;
      }
      valid.push(f);
    }
    setFiles(valid);
  };

  const runBatch = async () => {
    if (!files.length) return;
    setBusy(true);
    setError(null);
    try {
      const mediaIds: string[] = [];
      for (const f of files) {
        setStatus(`Uploading ${f.name}...`);
        const form = new FormData();
        form.append("file", f);
        const m = await apiRequest<MediaAsset>(ENDPOINTS.mediaUpload, { method: "POST", body: form });
        mediaIds.push(m.id);
      }
      await apiRequest(`${ENDPOINTS.analyses}/batch`, {
        method: "POST",
        body: JSON.stringify({ media_ids: mediaIds, model_profile: "balanced" }),
      });
      navigate(ROUTES.analyses);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Batch failed");
    } finally {
      setBusy(false);
      setStatus(null);
    }
  };

  return (
    <div style={{ maxWidth: 800 }} className="stack">
      <div>
        <h1 className="page-title">Batch Media Triage</h1>
        <p className="page-subtitle">Queue up to 10 images or clips simultaneously for probabilistic screening.</p>
      </div>
      <div className="card stack">
        {error && <div className="alert-error">{error}</div>}
        {status && <div className="alert-success">{status}</div>}
        <label className="dropzone">
          <input type="file" multiple accept="image/*,video/*" hidden onChange={(e) => onSelect(e.target.files)} />
          <Layers size={30} color="#0f766e" style={{ marginBottom: 8 }} />
          <div style={{ fontWeight: 600 }}>Click to select multiple images or videos</div>
          <div style={{ fontSize: "0.82rem", color: "var(--text-muted)" }}>Up to 10 files per batch</div>
        </label>
        {files.length > 0 && (
          <div className="stack" style={{ gap: 6 }}>
            {files.map((f) => (
              <div key={f.name} className="row-between card-elevated" style={{ padding: "8px 12px" }}>
                <span style={{ fontSize: "0.86rem" }}>{f.name}</span>
                <span className="mono" style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{formatBytes(f.size)}</span>
              </div>
            ))}
          </div>
        )}
        <div className="row" style={{ justifyContent: "flex-end" }}>
          <button type="button" className="btn btn-primary" disabled={!files.length || busy} onClick={runBatch}>
            {busy ? "Queuing Batch..." : `Queue ${files.length} File${files.length === 1 ? "" : "s"}`}
          </button>
        </div>
      </div>
    </div>
  );
};
