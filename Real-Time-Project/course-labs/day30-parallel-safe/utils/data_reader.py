"""Read test data from CSV or JSON into a list of dictionaries (Day 17)."""
import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_data(file_name: str) -> list[dict]:
    path = DATA_DIR / file_name
    if not path.exists():
        raise FileNotFoundError(f"Test data file not found: {path}")
    if path.suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    raise ValueError(f"Unsupported file type: {path.suffix}")
