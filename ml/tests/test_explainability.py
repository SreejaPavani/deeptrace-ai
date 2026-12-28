import unittest

import numpy as np

from deeptrace_ml.explainability.ela import compute_ela
from deeptrace_ml.explainability.frequency import compute_frequency_spectrum
from deeptrace_ml.explainability.region_extractor import extract_suspicious_regions


class TestExplainability(unittest.TestCase):
    def test_ela_fft_and_regions(self) -> None:
        rng = np.random.default_rng(1)
        rgb = rng.integers(30, 220, size=(240, 320, 3), dtype=np.uint8)
        rgb[80:160, 100:200] = [235, 20, 20]

        ela_score, ela_map, ela_rgb, _ = compute_ela(rgb)
        self.assertTrue(0.0 <= ela_score <= 1.0)
        self.assertEqual(ela_map.shape, (240, 320))
        self.assertEqual(ela_rgb.shape, (240, 320, 3))

        freq_score, fft_rgb, _ = compute_frequency_spectrum(rgb)
        self.assertTrue(0.0 <= freq_score <= 1.0)
        self.assertEqual(fft_rgb.shape, (240, 320, 3))

        regions = extract_suspicious_regions(ela_map, ela_map, ela_map)
        self.assertGreaterEqual(len(regions), 1)


if __name__ == "__main__":
    unittest.main()
