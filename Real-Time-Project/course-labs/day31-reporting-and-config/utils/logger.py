"""One log file per run: reports/test_run.log."""
import logging
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "reports" / "test_run.log"


def get_logger(name: str) -> logging.Logger:
    LOG_FILE.parent.mkdir(exist_ok=True)
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s"))
        logger.addHandler(handler)
    return logger
