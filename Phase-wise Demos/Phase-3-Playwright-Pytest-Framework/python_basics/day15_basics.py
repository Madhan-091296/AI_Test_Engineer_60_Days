"""Day 15 demo: Python basics through testing examples. Run: python python_basics/day15_basics.py"""

# Variables and types
username = "standard_user"
attempts = 3
price = float("$29.99".replace("$", ""))      # page text -> number
is_logged_in = False
print(type(username).__name__, type(attempts).__name__, type(price).__name__, type(is_logged_in).__name__)

# Strings
message = "Epic sadface: Username is required"
print("required" in message, message.split(": ")[1], len(message))

# Lists: is a price list sorted?
prices = [7.99, 9.99, 15.99, 15.99, 29.99, 49.99]
print("Sorted low to high:", prices == sorted(prices))

# Dictionaries: a dataset of test users
test_users = [
    {"username": "standard_user", "expect": "success"},
    {"username": "locked_out_user", "expect": "locked"},
    {"username": "", "expect": "username required"},
]

# Conditions + loops: boundary values for an age field 18-60
minimum, maximum = 18, 60
for value in [minimum - 1, minimum, minimum + 1, maximum - 1, maximum, maximum + 1]:
    status = "valid" if minimum <= value <= maximum else "invalid"
    print(f"age {value}: {status}")

# Mobile number validation (10 digits, starts with 6-9)
for number in ["9876543210", "5876543210", "98765", "98765abcde", ""]:
    if len(number) != 10:
        verdict = "Reject: must be 10 digits"
    elif not number.isdigit():
        verdict = "Reject: digits only"
    elif number[0] not in "6789":
        verdict = "Reject: must start with 6-9"
    else:
        verdict = "Accept"
    print(repr(number), "->", verdict)

# Test result summary
results = ["pass", "pass", "fail", "pass", "blocked", "fail", "pass"]
passed, failed = results.count("pass"), results.count("fail")
print(f"Pass rate: {passed / (passed + failed) * 100:.1f}%  (blocked: {results.count('blocked')})")
for user in test_users:
    print("Will test login for:", user["username"] or "<empty>", "->", user["expect"])
