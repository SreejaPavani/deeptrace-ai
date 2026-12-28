import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from deeptrace_ml.preprocessing.image_loader import load_image_rgb
from deeptrace_ml.preprocessing.quality_checks import assess_media_quality


class TestPreprocessing(unittest.TestCase):
    def test_load_and_quality_check(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            img_path = Path(td) / "sample.png"
            arr = np.full((256, 256, 3), 120, dtype=np.uint8)
            arr[60:180, 70:190] = [200, 150, 130]
            Image.fromarray(arr).save(img_path)

            rgb, meta = load_image_rgb(img_path)
            self.assertEqual(rgb.shape, (256, 256, 3))
            self.assertEqual(meta["width"], 256)

            warnings, metrics = assess_media_quality(rgb, meta["file_size_bytes"], is_video=False)
            self.assertIn("low_resolution_media", warnings)
            self.assertIn("blur_variance", metrics)


if __name__ == "__main__":
    unittest.main()
