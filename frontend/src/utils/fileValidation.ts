export const ACCEPTED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/bmp"];
export const ACCEPTED_VIDEO_TYPES = ["video/mp4", "video/webm", "video/quicktime", "video/x-msvideo"];

export function validateMediaFile(file: File): { ok: boolean; error?: string; mediaType?: "image" | "video" } {
  const name = file.name.toLowerCase();
  const isImage = ACCEPTED_IMAGE_TYPES.includes(file.type) || /\.(jpe?g|png|webp|bmp)$/.test(name);
  const isVideo = ACCEPTED_VIDEO_TYPES.includes(file.type) || /\.(mp4|webm|mov|avi|mkv)$/.test(name);
  if (!isImage && !isVideo) {
    return { ok: false, error: "Unsupported format. Upload JPG, PNG, WebP, MP4, WebM, or MOV." };
  }
  const maxMb = isVideo ? 250 : 25;
  if (file.size > maxMb * 1024 * 1024) {
    return { ok: false, error: `File exceeds the ${maxMb} MB limit for ${isVideo ? "video" : "image"} uploads.` };
  }
  return { ok: true, mediaType: isVideo ? "video" : "image" };
}
