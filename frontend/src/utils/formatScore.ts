export function formatPct(val: number | null | undefined, digits = 1): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "—";
  return `${(val * 100).toFixed(digits)}%`;
}

export function bandBadgeClass(band: string | null | undefined): string {
  switch (band) {
    case "low_indicators": return "badge badge-emerald";
    case "moderate_indicators": return "badge badge-amber";
    case "elevated_indicators":
    case "high_indicators": return "badge badge-red";
    default: return "badge badge-slate";
  }
}

export function formatLabel(slug: string): string {
  return slug.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

export function formatBytes(bytes: number | null | undefined): string {
  if (!bytes) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}
