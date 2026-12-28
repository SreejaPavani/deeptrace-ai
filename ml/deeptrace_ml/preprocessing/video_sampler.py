from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np

from .image_loader import resize_max_dim


def sample_video_frames(
    path: str | Path,
    max_frames: int = 24,
    max_dimension: int = 960,
) -> tuple[list[tuple[int, float, np.ndarray]], dict[str, Any]]:
    """Sample evenly spaced frames from a video file using OpenCV."""
    video_path = Path(path)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Unable to open video file: {video_path}")

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC) or 0)
        codec = "".join(chr((fourcc_int >> 8 * i) & 0xFF) for i in range(4)).strip() or "unknown"

        if total_frames <= 0:
            # Sequential fallback for containers without header frame count
            raw_frames: list[tuple[int, float, np.ndarray]] = []
            idx = 0
            while len(raw_frames) < max_frames * 3:
                ok, frame_bgr = cap.read()
                if not ok:
                    break
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                raw_frames.append((idx, round(idx / max(fps, 1.0), 3), resize_max_dim(rgb, max_dimension)))
                idx += 1
            total_frames = max(idx, 1)
            step = max(1, len(raw_frames) // max(1, max_frames))
            sampled = raw_frames[::step][:max_frames]
        else:
            count = min(max_frames, total_frames)
            indices = np.linspace(0, max(0, total_frames - 1), count, dtype=int).tolist()
            sampled = []
            seen: set[int] = set()
            for idx in indices:
                if idx in seen:
                    continue
                seen.add(idx)
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ok, frame_bgr = cap.read()
                if not ok:
                    continue
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                timestamp = round(idx / max(fps, 1.0), 3)
                sampled.append((int(idx), timestamp, resize_max_dim(rgb, max_dimension)))

        if not sampled:
            raise ValueError("No decodable frames found in uploaded video.")

        duration_sec = round(total_frames / max(fps, 1.0), 3)
        meta = {
            "width": width or int(sampled[0][2].shape[1]),
            "height": height or int(sampled[0][2].shape[0]),
            "analyzed_width": int(sampled[0][2].shape[1]),
            "analyzed_height": int(sampled[0][2].shape[0]),
            "fps": round(fps, 2),
            "frame_count": total_frames,
            "sampled_frame_count": len(sampled),
            "duration_sec": duration_sec,
            "codec": codec,
            "file_size_bytes": video_path.stat().st_size,
        }
        return sampled, meta
    finally:
        cap.release()
