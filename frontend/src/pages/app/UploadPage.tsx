import React, { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { UploadCloud } from "lucide-react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { MediaAsset } from "../../types/media";
import type { AnalysisSummary } from "../../types/analysis";
import { validateMediaFile } from "../../utils/fileValidation";
import { formatBytes } from "../../utils/formatScore";
import { ROUTES } from "../../routes/routePaths";

export const UploadPage: React.FC = () => {
  const navigate = useNavigate();
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [profile, setProfile] = useState("balanced");
  const [ack, setAck] = useState(true);
  const [drag, setDrag] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const pickFile = (f: File | null) => {
    setError(null);
    if (!f) return;
    const check = validateMediaFile(f);
    if (!check.ok) {
      setError(check.error || "Invalid file");
      return;
    }
    setFile(f);
    if (!title) setTitle(f.name.replace(/\.[^.]+$/, ""));
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Please select an image or video file to analyze.");
      return;
    }
    if (!ack) {
      setError("Please acknowledge the probabilistic detection disclaimer.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      const media = await apiRequest<MediaAsset>(ENDPOINTS.mediaUpload, { method: "POST", body: form });
      const analysis = await apiRequest<AnalysisSummary>(ENDPOINTS.analyses, {
        method: "POST",
        body: JSON.stringify({
          media_id: media.id,
          title: title || media.filename,
          model_profile: profile,
          acknowledged_disclaimer: true,
        }),
      });
      navigate(`${ROUTES.analysis(analysis.id)}/overview`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div style={{ maxWidth: 780 }} className="stack">
      <div>
        <h1 className="page-title">Upload Media for Forensic Analysis</h1>
        <p className="page-subtitle">Submit an image (JPG, PNG, WebP) or video (MP4, WebM, MOV) to run the PyTorch + OpenCV pipeline.</p>
      </div>

      <form className="card stack" onSubmit={submit}>
        {error && <div className="alert-error">{error}</div>}

        <div
          className={`dropzone ${drag ? "drag" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => { e.preventDefault(); setDrag(false); pickFile(e.dataTransfer.files?.[0] || null); }}
          onClick={() => inputRef.current?.click()}
        >
          <input
            ref={inputRef}
            type="file"
            accept="image/*,video/*"
            hidden
            onChange={(e) => pickFile(e.target.files?.[0] || null)}
          />
          <UploadCloud size={34} color="#0f766e" style={{ marginBottom: 10 }} />
          {file ? (
            <div>
              <div style={{ fontWeight: 700, marginBottom: 4 }}>{file.name}</div>
              <div style={{ fontSize: "0.82rem", color: "var(--text-secondary)" }}>
                {file.type || "media"} · {formatBytes(file.size)} — click to replace
              </div>
            </div>
          ) : (
            <div>
              <div style={{ fontWeight: 600, marginBottom: 4 }}>Drag &amp; drop image or video here, or click to browse</div>
              <div style={{ fontSize: "0.82rem", color: "var(--text-muted)" }}>Max 25 MB for images · Max 250 MB for videos</div>
            </div>
          )}
        </div>

        <div className="grid-2">
          <div>
            <label className="field-label">Case / Analysis Title</label>
            <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g., Press Briefing Clip" />
          </div>
          <div>
            <label className="field-label">Model Ensemble Profile</label>
            <select className="select" value={profile} onChange={(e) => setProfile(e.target.value)}>
              <option value="balanced">Balanced (CNN 40% / ViT 35% / FFT 13% / ELA 12%)</option>
              <option value="strict">Neural-Weighted (Higher CNN + ViT sensitivity)</option>
            </select>
          </div>
        </div>

        <label className="row" style={{ alignItems: "flex-start", gap: 10, fontSize: "0.84rem", color: "var(--text-secondary)", cursor: "pointer" }}>
          <input type="checkbox" checked={ack} onChange={(e) => setAck(e.target.checked)} style={{ marginTop: 3 }} />
          <span>I understand DeepTrace AI returns probabilistic manipulation indicators and not definitive proof of authenticity or forgery.</span>
        </label>

        <div className="row" style={{ justifyContent: "flex-end" }}>
          <button type="submit" className="btn btn-primary" disabled={busy}>
            {busy ? "Uploading & Queuing..." : "Start Forensic Analysis"}
          </button>
        </div>
      </form>
    </div>
  );
};
