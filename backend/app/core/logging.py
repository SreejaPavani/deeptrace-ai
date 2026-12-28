from __future__ import annotations

import logging
import sys


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("deeptrace")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


logger = setup_logging()
