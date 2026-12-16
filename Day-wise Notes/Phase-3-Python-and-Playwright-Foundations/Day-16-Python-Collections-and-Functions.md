# Day 16: Python Collections and Functions

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Real test data is never one value: it is a list of products, an order with many fields, a table of login attempts. Today you learn Python's four collections (lists, tuples, sets and dictionaries) and how to wrap logic in **functions** you can reuse and test. By the end you will read an API-style order (a dictionary inside a list inside a dictionary) and check its totals with your own functions.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Lists in depth, comprehensions, tuples, sets, dictionaries, nested data, useful built-ins, functions, parameters, return values, callbacks and `lambda` |
| Hands-on lab | 90 min | Check a ShopEasy order, compare expected and actual product lists, build reusable validators |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Create, change, sort, slice and loop over lists, and build lists with comprehensions.
2. Choose between a list, a tuple, a set and a dictionary for a job.
3. Read and change nested data such as an API response.
4. Write functions with parameters, defaults and return values, with a docstring.
5. Pass functions as arguments and write small `lambda` functions.

**Before you start.** Day 15 done.

## At work: where today's skill is used

> 🏢 **At work.** A food-delivery app's API returns each order as a block of nested data: the customer, a list of items with prices and quantities, the delivery fee, the coupon. The tester's job is to prove the total is right for 300 orders from last night's run. With lists, dictionaries and three small functions, it takes 15 lines and runs in a second.

## 1. Lists in depth

> 💡 **In plain words:** a list is a shopping list: items in order, numbered from 0, and you can add, remove and change items.

```python
products = ["Wireless Mouse", "Clean Code", "Desk Lamp"]

products.append("Rain Jacket")         # add at the end
products.insert(0, "Ceramic Mug")      # add at position 0
products.remove("Clean Code")          # remove by value (the first match)
last = products.pop()                  # remove and return the last item: "Rain Jacket"
print(products)                        # ['Ceramic Mug', 'Wireless Mouse', 'Desk Lamp']
print(products.index("Desk Lamp"))     # 2
print("Desk Lamp" in products)         # True
print(len(products), products[1:])     # 3 ['Wireless Mouse', 'Desk Lamp']
```

### `sort()` versus `sorted()`

```python
prices = [1299, 299, 799]
ordered = sorted(prices)               # a NEW sorted list: [299, 799, 1299]; prices is unchanged
prices.sort(reverse=True)              # sorts prices ITSELF, high to low: [1299, 799, 299]
```

In tests you almost always want `sorted(...)`: it does not change the data you are checking.

### Looping with positions and pairs

```python
for position, name in enumerate(["Mug", "Mouse", "Lamp"], start=1):
    print(position, name)                       # 1 Mug, 2 Mouse, 3 Lamp

expected = ["Mug", "Mouse"]
actual = ["Mug", "Mice"]
for exp, act in zip(expected, actual):          # walk two lists side by side
    print("OK" if exp == act else f"MISMATCH: expected {exp}, got {act}")
```

### List comprehensions: a new list in one line

> 💡 **In plain words:** a comprehension is a recipe card: "for each item in this list, give me this, but only if that".

```python
shown = ["Rs 299.00", "Rs 1,299.00", "Rs 799.00"]
prices = [float(t.replace("Rs", "").replace(",", "")) for t in shown]   # [299.0, 1299.0, 799.0]
cheap = [p for p in prices if p < 1000]                                  # [299.0, 799.0]
```

The same as a loop with `append`, shorter. Use comprehensions when the logic fits on one line; otherwise use a normal loop.

## 2. Tuples: fixed groups

A tuple is like a list that cannot change. Use it for values that belong together.

```python
credentials = ("asha@shopeasy.test", "Passw0rd!")
email, password = credentials          # "unpacking": two variables at once
```

You will see tuples in Pytest's `parametrize` (Day 23): each tuple is one test case.

## 3. Sets: unique items and comparisons

> 💡 **In plain words:** a set is a bag of unique stickers: no duplicates, no order, and you can quickly see which stickers two bags have in common.

```python
expected = {"Clean Code", "Lessons Learned in Software Testing", "The Pragmatic Programmer"}
actual = {"Clean Code", "The Pragmatic Programmer", "Desk Lamp"}

print(expected - actual)       # missing:    {'Lessons Learned in Software Testing'}
print(actual - expected)       # unexpected: {'Desk Lamp'}
print(expected & actual)       # in both
print(len(set(["a", "b", "a"])))   # 2: duplicates removed
```

Sets turn "are these the same products, whatever the order?" into one line, with a clear list of what is missing and what is extra.

## 4. Dictionaries: named values

> 💡 **In plain words:** a dictionary is a phone book: look up a **key** (a name) to get its **value**, instantly.

```python
product = {"id": 1, "name": "Wireless Mouse", "price": 799.0, "stock": 25}

print(product["name"])                  # Wireless Mouse
print(product.get("rating"))            # None: .get() does not fail when the key is missing
print(product.get("rating", "no rating"))
product["stock"] = 24                   # change a value
product["final_sale"] = False           # add a key
print(list(product.keys()))
for key, value in product.items():
    print(f"{key} = {value}")
```

`product["rating"]` (a missing key with square brackets) stops the program with `KeyError`. Use `.get()` when a key may be missing.

### Nested data: what APIs return

This is a real ShopEasy order as the API returns it (Day 34), shortened to the fields we need today:

```python
order = {
    "number": "SE-10001",
    "status": "Placed",
    "items": [
        {"name": "Wireless Mouse", "price": 799.0, "quantity": 2},
        {"name": "Clean Code", "price": 599.0, "quantity": 1},
    ],
    "discount": 200.0,
    "delivery_fee": 149.0,
    "total": 2146.0,
    "shipping": {"city": "Bengaluru", "pin": "560001"},
}

print(order["items"][0]["name"])        # Wireless Mouse: key, then position, then key
print(order["shipping"]["pin"])         # 560001
names = [item["name"] for item in order["items"]]
```

Read nested data from the outside in: `order` → `["items"]` (a list) → `[0]` (the first dictionary) → `["name"]`.

### A list of dictionaries: a table of test data

```python
login_cases = [
    {"email": "asha@shopeasy.test", "password": "Passw0rd!", "expected": "success"},
    {"email": "asha@shopeasy.test", "password": "wrong", "expected": "Email or password is incorrect."},
    {"email": "locked@shopeasy.test", "password": "Passw0rd!", "expected": "Your account is locked. Contact support."},
]
for case in login_cases:
    print(case["email"], "->", case["expected"])
```

Each dictionary is one row of a test-data table. On Day 17 you will load exactly this from a CSV file.

### Which collection for which job?

| Collection | Ordered | Changeable | Duplicates | Use it for |
| --- | --- | --- | --- | --- |
| list `[...]` | yes | yes | yes | Items shown on a page, in order |
| tuple `(...)` | yes | no | yes | Fixed groups: one test case's values |
| set `{...}` | no | yes | no | Unique items; comparing expected and actual |
| dict `{k: v}` | yes (insertion) | yes | keys no | One record: a product, an order, a test-data row |

## 5. Useful built-in functions

```python
prices = [799, 599, 1299]
print(len(prices), sum(prices), min(prices), max(prices))     # 3 2697 599 1299
print(any(p > 1000 for p in prices))                           # True: at least one
print(all(p > 0 for p in prices))                              # True: every one
print(sorted(["mug", "Lamp", "apple"], key=str.lower))         # ['apple', 'Lamp', 'mug']
```

## 6. Functions

> 💡 **In plain words:** a function is a recipe with a name. Write "how to check a PIN code" once, then just call `is_valid_pin(...)` whenever you need it.

```python
def is_valid_pin(pin: str) -> bool:
    """Return True if pin is 6 digits and does not start with 0 (the ShopEasy rule)."""
    return len(pin) == 6 and pin.isdigit() and pin[0] != "0"

print(is_valid_pin("560001"))   # True
print(is_valid_pin("060001"))   # False
```

- `def` names the function; the indented block is its body.
- **Parameters** (`pin`) are the inputs; **arguments** (`"560001"`) are the values you pass.
- `return` sends a result back. A function without `return` returns `None`.
- The text in triple quotes is a **docstring**: what the function does. `: str` and `-> bool` are **type hints**: they document the types and help VS Code warn you.

### Defaults and keyword arguments

```python
def order_total(subtotal: float, coupon: str | None = None, delivery: str = "standard") -> float:
    """Total = subtotal - FIRST10 discount (10%, at most Rs 200) + Rs 149 for express delivery."""
    discount = min(subtotal * 0.10, 200) if coupon == "FIRST10" else 0
    fee = 149 if delivery == "express" else 0
    return round(subtotal - discount + fee, 2)

print(order_total(799))                                    # 799
print(order_total(7999, coupon="FIRST10", delivery="express"))   # 7948
print(order_total(1000, "FIRST10"))                        # 900.0
```

Calling with names (`coupon="FIRST10"`) makes the call readable and the order of arguments free.

### Returning several values

```python
def split_money(text: str) -> tuple[str, float]:
    currency, amount = text.split(" ")
    return currency, float(amount.replace(",", ""))

currency, amount = split_money("Rs 1,299.00")     # ('Rs', 1299.0)
```

### Scope: where a variable lives

Variables created inside a function exist only inside it. Pass values in as parameters and get results out with `return`, instead of changing variables outside the function. Functions that only depend on their inputs are easy to test.

### Good functions

One job; a name that is a verb (`is_valid_pin`, `parse_price`, `order_total`); a docstring; return values instead of printing; short enough to read without scrolling.

## 7. Functions as values: callbacks and `lambda`

> 💡 **In plain words:** passing a function is leaving a note for someone: "when the doorbell rings, do this". You do not ring the bell yourself; you say what should happen when it rings.

A function is a value: you can pass it to another function, which calls it later. Such a function is a **callback**. Playwright uses callbacks for events that happen at an unknown moment, such as a pop-up message (Day 22) or a network request (Day 29):

```python
def on_dialog(dialog):
    print("Pop-up said:", dialog.message)
    dialog.accept()

page.on("dialog", on_dialog)          # pass the function itself: no brackets after on_dialog
```

A **lambda** is a tiny function without a name, written on one line:

```python
products = [{"name": "Mug", "price": 299}, {"name": "Lamp", "price": 1299}, {"name": "Mouse", "price": 799}]
cheapest_first = sorted(products, key=lambda p: p["price"])      # sort by the price field
print([p["name"] for p in cheapest_first])                      # ['Mug', 'Mouse', 'Lamp']
```

> ⚠️ **Common mistake:** `page.on("dialog", on_dialog())` calls the function immediately and passes its result (`None`). Pass the function, not its result.

## 8. Hands-on lab (90 min)

### Part A: Check an order's totals (35 min)

In `order_check.py`, paste the `order` dictionary from section 4 and write:

```python
def subtotal(order: dict) -> float:
    return round(sum(item["price"] * item["quantity"] for item in order["items"]), 2)


def check_order(order: dict) -> list[str]:
    """Return a list of problems; an empty list means the order is correct."""
    problems = []
    expected_total = round(subtotal(order) - order["discount"] + order["delivery_fee"], 2)
    if expected_total != order["total"]:
        problems.append(f"total is {order['total']}, expected {expected_total}")
    if order["discount"] > 200:
        problems.append(f"discount {order['discount']} is above the Rs 200 cap")
    if not order["shipping"]["pin"].isdigit():
        problems.append("PIN code is not numeric")
    return problems


print(check_order(order) or "Order OK")
```

Then break the order on purpose three ways (total 2000, discount 250, PIN "56OOO1" with letter O) and check each problem is reported.

### Part B: Expected versus actual products (20 min)

The Books category should show exactly three products. The page shows:

```python
expected = {"Clean Code", "Lessons Learned in Software Testing", "The Pragmatic Programmer"}
shown = ["Clean Code", "The Pragmatic Programmer", "Clean Code"]
```

Using sets, print what is missing, what is unexpected, and whether anything is shown twice (compare `len(shown)` with `len(set(shown))`).

### Part C: A validators module (35 min)

Create `validators.py` with four functions, each with a docstring and type hints:

- `is_valid_mobile(number)`: 10 digits starting with 6 to 9.
- `is_valid_pin(pin)`: 6 digits, not starting with 0.
- `is_valid_upi(upi_id)`: text, then `@`, then at least two letters (for example `asha@okbank`).
- `parse_rs(text)`: `"Rs 1,299.00"` → `1299.0`, and `"Free"` → `0.0`.

Below them, loop over a list of good and bad values for each and print the result. Keep this file: you will turn these loops into real tests on Day 23.

## 9. Assignment (due before Day 17)

1. Finish the validators module with at least 5 test values per function, including boundaries.
2. Write `sort_check(products, key, reverse=False)` that returns True if a list of product dictionaries is sorted by that key, and use it for price and name.
3. Ask an AI tool to review `validators.py` for missing edge cases. List which of its suggestions are real cases and which are wrong.

## 10. Quiz

<details><summary>1. What is the difference between `sorted(prices)` and `prices.sort()`?</summary>

`sorted` returns a new sorted list and leaves the original unchanged; `.sort()` changes the list itself and returns `None`.

</details>

<details><summary>2. When would you use a set instead of a list?</summary>

When you need unique items or want to compare two groups regardless of order (missing and unexpected items).

</details>

<details><summary>3. How do you read the PIN code from `order` in section 4?</summary>

`order["shipping"]["pin"]`.

</details>

<details><summary>4. What is the difference between `product["rating"]` and `product.get("rating")` when the key is missing?</summary>

Square brackets raise `KeyError`; `.get()` returns `None` (or the default you give).

</details>

<details><summary>5. What does a function return if it has no `return` statement?</summary>

`None`.

</details>

<details><summary>6. Rewrite as a comprehension: a list of the names of products whose price is under 1000.</summary>

`[p["name"] for p in products if p["price"] < 1000]`

</details>

<details><summary>7. What is wrong with `page.on("dialog", handle())`?</summary>

It calls `handle` immediately and passes its result. Pass the function itself: `page.on("dialog", handle)`.

</details>

<details><summary>8. What does `sorted(products, key=lambda p: p["price"])` do?</summary>

Returns the product dictionaries sorted by their price, cheapest first.

</details>

## 11. Interview questions with model answers

<details><summary>1. Explain list, tuple, set and dictionary with a testing example each.</summary>

A list for products shown on a page in order; a tuple for one fixed test case's inputs; a set to compare expected and actual products regardless of order and find missing or extra ones; a dictionary for one record, such as an order returned by an API.

</details>

<details><summary>2. How would you verify an API response's totals in Python?</summary>

Read the items list, compute the subtotal with a comprehension, apply the business rules (discount cap, delivery fee) in a small function, round to two decimals and compare with the response's total; report every difference, not just the first.

</details>

<details><summary>3. What makes a function easy to test?</summary>

It does one job, gets everything it needs from its parameters, returns a result instead of printing or changing outside variables, and has no hidden side effects.

</details>

## 12. Recap

1. Lists keep order; comprehensions build new lists in one line; prefer `sorted()` in tests.
2. Sets compare groups: `expected - actual` is what is missing.
3. Dictionaries hold records; APIs return nested dictionaries and lists; read them from the outside in.
4. Functions package logic: parameters in, `return` out, a docstring on top.
5. Functions are values: callbacks and `lambda` let other code call your code later.
