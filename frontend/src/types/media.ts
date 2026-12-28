export interface MediaAsset {
  id: string;
  filename: string;
  media_type: "image" | "video";
  mime_type: string;
  size_bytes: number;
  sha256: string;
  width: number | null;
  height: number | null;
  duration_sec: number | null;
  upload_status: string;
  stream_url: string;
  thumbnail_url: string | null;
  expires_at: string | null;
  created_at: string | null;
}
