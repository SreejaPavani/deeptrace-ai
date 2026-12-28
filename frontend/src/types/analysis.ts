export interface ModelChannel {
  model: string;
  display_name: string;
  score: number;
  weight: number;
  runtime_mode: string;
  calibration_note: string;
  details: Record<string, unknown>;
}

export interface AnalysisSummary {
  id: string;
  media_id: string;
  title: string;
  media_type: "image" | "video";
  filename: string | null;
  thumbnail_url: string | null;
  model_profile: string;
  status: string;
  progress_pct: number;
  status_message: string;
  error_message: string | null;
  assessment: {
    manipulation_likelihood: number | null;
    confidence_interval_95: [number | null, number | null] | null;
    likelihood_band: string | null;
    likelihood_band_label: string;
    likelihood_band_color: string;
    model_disagreement: string | null;
    disagreement_index: number | null;
    media_quality_warnings: string[];
    disclaimer: string;
  };
  model_breakdown: Record<string, ModelChannel>;
  runtime_mode: string;
  processing_ms: number;
  artifacts?: Record<string, string>;
  metadata_signals?: Record<string, unknown>;
  created_at: string | null;
  completed_at: string | null;
}
