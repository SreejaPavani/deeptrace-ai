import React from "react";

export const PrivacyPage: React.FC = () => (
  <div className="container stack" style={{ paddingTop: 36, maxWidth: 820 }}>
    <h1 className="page-title">Privacy &amp; Data Retention Policy</h1>
    <div className="card stack" style={{ color: "var(--text-secondary)", fontSize: "0.92rem" }}>
      <p style={{ margin: 0 }}>Uploaded images, videos, face crops, and generated heatmaps are isolated per account using UUID-keyed storage paths and authenticated API access.</p>
      <p style={{ margin: 0 }}>Analysts can configure automatic deletion windows (1–365 days) under <strong>Settings → Data Retention</strong> or permanently delete any analysis and its derived artifacts immediately.</p>
      <p style={{ margin: 0 }}>Shared report links use cryptographically random tokens with explicit expiry dates and instant revocation controls.</p>
    </div>
  </div>
);
