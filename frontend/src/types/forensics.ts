export interface RegionFinding {
  id: string;
  label: string;
  artifact_type: string;
  x: number;
  y: number;
  width: number;
  height: number;
  score: number;
  frame_index: number;
  timestamp_sec: number;
  explanation: string;
}

export interface FaceArtifact {
  id: string;
  face_index: number;
  x: number;
  y: number;
  width: number;
  height: number;
  manipulation_score: number;
  symmetry_score: number;
  sharpness_ratio: number;
  color_mismatch_score: number;
  blink_anomaly_flag: boolean;
  lip_sync_variance: number;
  landmark_drift: number;
  crop_url: string | null;
  notes: string;
}

export interface TimelinePoint {
  frame_index: number;
  timestamp_sec: number;
  score: number;
  smoothed_score: number;
  cnn_score: number;
  vit_score: number;
  temporal_diff: number;
  flagged: boolean;
}
