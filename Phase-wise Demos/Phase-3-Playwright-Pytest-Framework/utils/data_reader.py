"""Read test data from CSV, JSON or Excel into a list of dictionaries (Day 16)."""
import csv
import json
from pathlib import Path

from openpyxl import load_workbook

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def read_data(file_name: str, sheet: str | None = None) -> list[dict]:
    path = DATA_DIR / file_name
    if not path.exists():
        raise FileNotFoundError(f"Test data file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    if suffix == ".json":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else [data]
    if suffix == ".xlsx":
        wb = load_workbook(path, read_only=True)
        ws = wb[sheet] if sheet else wb.active
        rows = list(ws.iter_rows(values_only=True))
        wb.close()
        header = [str(h) for h in rows[0]]
        return [{k: ("" if v is None else str(v)) for k, v in zip(header, row)} for row in rows[1:]]
    raise ValueError(f"Unsupported file type: {suffix}")
