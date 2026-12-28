"""Benchmark DeepTrace AI PyTorch + OpenCV image inference latency on current hardware."""
from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "ml"))

from deeptrace_ml.pipeline import ForensicsPipeline


def main() -> None:
    pipeline = ForensicsPipeline()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bench.jpg"
        arr = np.random.default_rng(0).integers(20, 230, size=(512, 768, 3), dtype=np.uint8)
        Image.fromarray(arr).save(p, format="JPEG", quality=92)
        t0 = time.perf_counter()
        out = pipeline.analyze_image(p, Path(td) / "out")
        dt = (time.perf_counter() - t0) * 1000
        print(f"Device: {pipeline.device} | Latency: {dt:.1f} ms | Score: {out.manipulation_likelihood} ({out.likelihood_band})")


if __name__ == "__main__":
    main()
