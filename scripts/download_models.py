"""Helper script to inspect expected pretrained checkpoint locations for DeepTrace AI."""
from __future__ import annotations

from pathlib import Path

WEIGHTS_DIR = Path(__file__).resolve().parents[1] / "ml" / "weights"
EXPECTED = {
    "efficientnet_b4_forensics.pt": "Fine-tuned EfficientNet-B4 spatial detector state dict",
    "vit_b16_forensics.pt": "Fine-tuned ViT-B/16 global patch analyzer state dict",
}


def main() -> None:
    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Checking weights directory: {WEIGHTS_DIR}")
    for fname, desc in EXPECTED.items():
        p = WEIGHTS_DIR / fname
        status = "FOUND" if p.exists() else "MISSING (running signal-calibrated baseline)"
        print(f" - {fname}: {status} — {desc}")


if __name__ == "__main__":
    main()
