import React, { useState } from "react";

export const ContactPage: React.FC = () => {
  const [sent, setSent] = useState(false);
  return (
    <div className="container" style={{ paddingTop: 36, maxWidth: 680 }}>
      <h1 className="page-title">Contact &amp; Research Partnerships</h1>
      <p className="page-subtitle" style={{ marginBottom: 20 }}>Reach the DeepTrace AI team for research access or abuse reporting.</p>
      <div className="card">
        {sent ? (
          <div className="alert-success">Thank you — your message has been recorded for review by the forensics team.</div>
        ) : (
          <form className="stack" onSubmit={(e) => { e.preventDefault(); setSent(true); }}>
            <div><label className="field-label">Name</label><input className="input" required placeholder="Your name" /></div>
            <div><label className="field-label">Email</label><input className="input" type="email" required placeholder="you@organization.com" /></div>
            <div><label className="field-label">Message</label><textarea className="textarea" rows={4} required placeholder="Tell us about your use case or inquiry..." /></div>
            <button type="submit" className="btn btn-primary">Send Message</button>
          </form>
        )}
      </div>
    </div>
  );
};
