from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageOps


def load_image_rgb(path: str | Path, max_dimension: int = 1280) -> tuple[np.ndarray, dict[str, Any]]:
    """Load an image into an RGB uint8 numpy array while respecting EXIF orientation."""
    img_path = Path(path)
    with Image.open(img_path) as pil_img:
        orig_w, orig_h = pil_img.size
        img_format = pil_img.format or img_path.suffix.lstrip(".").upper()
        img_mode = pil_img.mode
        exif_raw = {}
        try:
            exif_data = pil_img.getexif()
            if exif_data:
                for tag_id, value in list(exif_data.items())[:25]:
                    exif_raw[str(tag_id)] = str(value)[:120]
        except Exception:
            pass
        oriented = ImageOps.exif_transpose(pil_img).convert("RGB")
        w, h = oriented.size
        if max(w, h) > max_dimension:
            scale = max_dimension / float(max(w, h))
            oriented = oriented.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
        arr = np.asarray(oriented, dtype=np.uint8)

    meta = {
        "width": orig_w,
        "height": orig_h,
        "analyzed_width": int(arr.shape[1]),
        "analyzed_height": int(arr.shape[0]),
        "format": img_format,
        "color_mode": img_mode,
        "exif_tag_count": len(exif_raw),
        "exif_sample": exif_raw,
        "file_size_bytes": img_path.stat().st_size,
    }
    return arr, meta


def save_rgb(arr: np.ndarray, path: str | Path) -> str:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(out_path, format="PNG")
    return str(out_path)


def resize_max_dim(arr: np.ndarray, max_dimension: int = 960) -> np.ndarray:
    h, w = arr.shape[:2]
    if max(h, w) <= max_dimension:
        return arr
    scale = max_dimension / float(max(h, w))
    new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))
    return cv2.resize(arr, (new_w, new_h), interpolation=cv2.INTER_AREA)
