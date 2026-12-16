"""The QA actions our Bedrock Agent can call. Plain Python, so they are easy to test.
Used two ways: run locally via RETURN_CONTROL (agent_invoke.py), or inside AWS Lambda (lambda_handler below)."""
import json

KNOWN_BUGS = [
    {"id": "BUG-101", "title": "Cart badge does not update after Add to cart for problem_user", "severity": "Major"},
    {"id": "BUG-102", "title": "Last name field does not keep text on checkout for problem_user", "severity": "Critical"},
    {"id": "BUG-103", "title": "Finish does not complete the order for error_user", "severity": "Critical"},
    {"id": "BUG-105", "title": "Sorting has no effect for problem_user", "severity": "Major"},
]
EXIT_CRITERIA = "All High test cases executed; pass rate at least 95%; no open Critical bugs; AI eval gate passed."
TAX_RATE = 0.08

# The function schema the agent sees (CreateAgentActionGroup -> functionSchema). Descriptions matter: the model
# reads them to decide when to call each function and what to pass.
FUNCTIONS = [
    {"name": "find_known_bugs",
     "description": "Search the known bug list by keyword (user name, page or symptom). Returns matching bugs.",
     "parameters": {"keyword": {"type": "string", "description": "e.g. checkout, error_user, sorting",
                                "required": True}}},
    {"name": "get_release_exit_criteria",
     "description": "Return the team's release exit criteria.",
     "parameters": {}},
    {"name": "calculate_checkout_totals",
     "description": "Compute item total, 8% tax and total for a list of item prices in dollars.",
     "parameters": {"item_prices": {"type": "string", "description": "comma separated, e.g. 29.99,9.99",
                                    "required": True}}},
]


def run_action(function: str, params: dict) -> str:
    """Execute one action with validated inputs; always return text the agent can read."""
    if function == "find_known_bugs":
        keyword = str(params.get("keyword", "")).lower()[:100]
        hits = [b for b in KNOWN_BUGS if keyword and keyword in b["title"].lower()]
        return json.dumps(hits) if hits else "No known bugs match."
    if function == "get_release_exit_criteria":
        return EXIT_CRITERIA
    if function == "calculate_checkout_totals":
        try:
            prices = [float(p) for p in str(params.get("item_prices", "")).split(",") if p.strip()]
        except ValueError:
            return "Error: item_prices must be numbers separated by commas."
        item_total = round(sum(prices), 2)
        tax = round(item_total * TAX_RATE, 2)
        return json.dumps({"item_total": item_total, "tax": tax, "total": round(item_total + tax, 2)})
    return f"Error: unknown function {function}"


def to_params(parameters: list[dict] | None) -> dict:
    """Bedrock sends parameters as [{'name':..., 'type':..., 'value':...}]."""
    return {p["name"]: p["value"] for p in (parameters or [])}


def lambda_handler(event, context):
    """AWS Lambda executor for the action group (the alternative to RETURN_CONTROL)."""
    body = run_action(event["function"], to_params(event.get("parameters")))
    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup": event["actionGroup"],
            "function": event["function"],
            "functionResponse": {"responseBody": {"TEXT": {"body": body}}},
        },
    }
