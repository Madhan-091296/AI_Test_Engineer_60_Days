"""Read prices the way the page shows them: 'Rs 1,299.00' -> 1299.0, '- Rs 200.00' -> 200.0, 'Free' -> 0.0."""
import re


def parse_rs(text: str) -> float:
    if text.strip().lower() == "free":
        return 0.0
    match = re.search(r"Rs\s*([\d,]+\.\d{2})", text)
    if not match:
        raise ValueError(f"No rupee amount in {text!r}")
    return float(match.group(1).replace(",", ""))


def rs(amount: float) -> str:
    """Format like the page: 1299 -> 'Rs 1,299.00'."""
    return f"Rs {amount:,.2f}"
