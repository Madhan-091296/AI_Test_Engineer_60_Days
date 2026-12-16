"""Day 16 demo: functions, classes, inheritance, exceptions and reading test data files.
Run from the project root: python python_basics/day16_oop_and_files.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.data_reader import read_data  # noqa: E402


# Functions with defaults and return values
def is_valid_mobile(number: str) -> bool:
    return len(number) == 10 and number.isdigit() and number[0] in "6789"


def login_data(username, password="secret_sauce"):
    return {"username": username, "password": password}


# Classes and inheritance
class TestResult:
    def __init__(self, test_id, status, seconds):
        self.test_id, self.status, self.seconds = test_id, status, seconds

    def __repr__(self):
        return f"TestResult({self.test_id!r}, {self.status!r})"


class FlakyAwareResult(TestResult):          # inherits __init__ and __repr__
    def is_suspicious(self):
        return self.status == "pass" and self.seconds > 10


def pass_rate(results):
    executed = [r for r in results if r.status in ("pass", "fail")]
    return sum(r.status == "pass" for r in executed) / len(executed) * 100


# Exceptions
def read_price(text):
    try:
        return float(text.replace("$", ""))
    except ValueError:
        print(f"  could not read a price from {text!r}")
        return None


if __name__ == "__main__":
    print(is_valid_mobile("9876543210"), login_data("locked_out_user"))
    results = [FlakyAwareResult("TC-1", "pass", 2), FlakyAwareResult("TC-2", "fail", 3),
               FlakyAwareResult("TC-3", "pass", 14)]
    print(results, f"pass rate {pass_rate(results):.0f}%",
          "suspicious:", [r.test_id for r in results if r.is_suspicious()])
    print(read_price("$29.99"), read_price("free"))

    # Same reader the framework uses: CSV and JSON into lists of dictionaries
    for row in read_data("login_errors.csv"):
        print("CSV:", row["case"], "->", row["expected_error"])
    for row in read_data("checkout_errors.json"):
        print("JSON:", row["case"], "->", row["error"])
    try:
        read_data("missing.csv")
    except FileNotFoundError as error:
        print("Handled:", error.__class__.__name__)
