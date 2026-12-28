import React from "react";

interface Props {
  level: string | null | undefined;
  index?: number | null;
}

export const DisagreementBadge: React.FC<Props> = ({ level, index }) => {
  const norm = (level || "low").toLowerCase();
  const cls = norm === "high" ? "badge badge-red" : norm === "moderate" ? "badge badge-amber" : "badge badge-emerald";
  const label = norm === "high" ? "High Model Disagreement" : norm === "moderate" ? "Moderate Disagreement" : "Low Disagreement";
  return (
    <span className={cls} title="Spread across CNN, ViT, frequency, and temporal analyzers">
      {label}
      {index !== null && index !== undefined ? ` (${(index * 100).toFixed(0)}%)` : ""}
    </span>
  );
};
