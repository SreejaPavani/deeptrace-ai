import sys
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app


class TestBackendAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_and_capabilities(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

        cap = self.client.get("/api/v1/system/capabilities")
        self.assertEqual(cap.status_code, 200)
        self.assertTrue(cap.json()["probabilistic_only"])

    def test_models_info_public(self) -> None:
        r = self.client.get("/api/v1/models/info")
        self.assertEqual(r.status_code, 200)
        self.assertIn("models", r.json())


if __name__ == "__main__":
    unittest.main()
