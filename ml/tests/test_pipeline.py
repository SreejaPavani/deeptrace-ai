import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from deeptrace_ml.pipeline import ForensicsPipeline


class TestPipeline(unittest.TestCase):
    def test_image_pipeline_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            img_path = Path(td) / "probe.jpg"
            out_dir = Path(td) / "out"
            rng = np.random.default_rng(42)
            arr = rng.integers(40, 210, size=(384, 512, 3), dtype=np.uint8)
            arr[90:270, 160:340] = [190, 145, 125]
            Image.fromarray(arr).save(img_path, format="JPEG", quality=92)

            stages: list[str] = []
            pipeline = ForensicsPipeline()
            res = pipeline.analyze_image(img_path, out_dir, progress_cb=lambda s, p, m: stages.append(s))

            self.assertEqual(res.media_type, "image")
            self.assertTrue(0.0 <= res.manipulation_likelihood <= 1.0)
            self.assertEqual(len(res.confidence_interval_95), 2)
            self.assertIn("completed", stages)
            for fname in res.artifact_files.values():
                self.assertTrue((out_dir / fname).exists())


if __name__ == "__main__":
    unittest.main()
