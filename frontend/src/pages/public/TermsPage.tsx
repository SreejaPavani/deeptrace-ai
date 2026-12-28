import React from "react";

export const TermsPage: React.FC = () => (
  <div className="container stack" style={{ paddingTop: 36, maxWidth: 820 }}>
    <h1 className="page-title">Terms of Use &amp; Responsible AI Guidelines</h1>
    <div className="card stack" style={{ color: "var(--text-secondary)", fontSize: "0.92rem" }}>
      <p style={{ margin: 0 }}>DeepTrace AI may only be used for lawful media verification, cybersecurity research, journalism corroboration, and trust-and-safety triage.</p>
      <p style={{ margin: 0 }}><strong>Prohibited misuse:</strong> Outputs must not be represented as infallible or standalone evidentiary proof in legal, disciplinary, or defamatory claims without independent verification.</p>
    </div>
  </div>
);
