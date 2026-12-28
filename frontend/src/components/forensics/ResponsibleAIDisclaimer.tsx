import React from "react";
import { AlertTriangle } from "lucide-react";

interface Props {
  compact?: boolean;
  text?: string;
}

export const ResponsibleAIDisclaimer: React.FC<Props> = ({ compact, text }) => (
  <div className="disclaimer-bar" role="note">
    <AlertTriangle size={compact ? 15 : 18} style={{ flexShrink: 0, marginTop: 2 }} />
    <span>
      <strong>Probabilistic Assessment Only:</strong>{" "}
      {text ||
        "DeepTrace AI estimates potential AI manipulation indicators—it cannot definitively prove whether media is authentic or fake. Always verify with independent sources and human review."}
    </span>
  </div>
);
