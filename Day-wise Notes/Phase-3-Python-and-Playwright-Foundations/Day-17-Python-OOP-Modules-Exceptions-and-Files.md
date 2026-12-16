# Day 17: Python OOP, Modules, Exceptions and Files

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Real test frameworks are built from classes, split into modules, protected against errors, and fed by test-data files. Today you learn all four: you model a ShopEasy cart as a class, organise code into a project with a virtual environment, handle errors on purpose, and build the data reader you will use in every framework from now on.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Classes and objects, the four OOP ideas, dataclasses, modules and packages, virtual environments and pip, exceptions, files with pathlib, CSV, JSON and Excel, `with` blocks |
| Hands-on lab | 90 min | A `Cart` class with rules, and a test-data reader for CSV, JSON and Excel |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Write classes with attributes and methods, and use inheritance.
2. Explain encapsulation, inheritance, polymorphism and abstraction with testing examples.
3. Split code into modules and packages, and manage dependencies in a virtual environment.
4. Raise and handle exceptions deliberately.
5. Read and write CSV, JSON and Excel test data safely.

**Before you start.** Days 15 and 16 done.

## At work: where today's skill is used

> 🏢 **At work.** A logistics company's test scripts have grown to 15 files, each with its own copy of the login code and its own hard-coded test data. When the login page changes, someone fixes 15 places; when the business adds a new delivery zone, someone edits 40 tests. Classes put each piece of logic in one place; data files let the business add test cases without touching code.

## 1. Classes and objects

> 💡 **In plain words:** a **class** is a blueprint for a house; an **object** is an actual house built from it. Many houses (objects) can come from one blueprint, each with its own paint colour (data).

```python
class Cart:
    """A shopping cart that follows the ShopEasy rules."""

    MAX_QUANTITY = 10                         # a class attribute: the same for every cart

    def __init__(self, owner: str):
        self.owner = owner                    # instance attributes: each cart has its own
        self.items: dict[str, dict] = {}

    def add(self, name: str, price: float, quantity: int = 1) -> None:
        current = self.items.get(name, {"price": price, "quantity": 0})
        current["quantity"] += quantity
        self.items[name] = current

    def subtotal(self) -> float:
        return round(sum(i["price"] * i["quantity"] for i in self.items.values()), 2)

    def __repr__(self) -> str:
        return f"Cart({self.owner!r}, {len(self.items)} products)"


asha_cart = Cart("Asha")
asha_cart.add("Wireless Mouse", 799, 2)
asha_cart.add("Clean Code", 599)
asha_cart.add("Wireless Mouse", 799)          # adds up, like the real ShopEasy cart
print(asha_cart, asha_cart.subtotal())        # Cart('Asha', 2 products) 2996
```

- `__init__` runs when an object is created; it sets the object's starting data.
- `self` is the object the method is working on: `asha_cart.subtotal()` runs `subtotal` with `self = asha_cart`.
- `__repr__` decides how the object is printed: useful in error messages.

### The four OOP ideas, in testing terms

![OOP ideas](../images/d17-oop.svg)

| Idea | Meaning | Testing example |
| --- | --- | --- |
| Encapsulation | Keep data and the code that uses it together; hide details | A `LoginPage` class hides its locators; tests call `login(email, password)` |
| Inheritance | A class reuses another class's code | `LoginPage(BasePage)` gets `open()` from `BasePage` |
| Polymorphism | Different classes, same method name | Every page object has `open()`, each with its own address |
| Abstraction | Expose what something does, not how | Tests say `cart.apply_coupon("FIRST10")`, not "fill this box, click that button" |

### Inheritance

```python
class BasePage:
    PATH = "/"

    def __init__(self, base_url: str):
        self.base_url = base_url

    def url(self) -> str:
        return self.base_url + self.PATH


class LoginPage(BasePage):
    PATH = "/login"                          # overrides the parent's value

    def login(self, email: str, password: str) -> str:
        return f"Logging in at {self.url()} as {email}"


page = LoginPage("http://127.0.0.1:8000")
print(page.url())                            # http://127.0.0.1:8000/login  (url() is inherited)
print(page.login("asha@shopeasy.test", "x"))
```

This is exactly the shape of the page objects you will build on Day 24.

### Dataclasses: classes that mostly hold data

```python
from dataclasses import dataclass

@dataclass
class Customer:
    name: str
    email: str
    password: str = "Passw0rd!"

asha = Customer("Asha Rao", "asha@shopeasy.test")
print(asha)                    # Customer(name='Asha Rao', email='asha@shopeasy.test', password='Passw0rd!')
print(asha == Customer("Asha Rao", "asha@shopeasy.test"))   # True: compared by their data
```

`@dataclass` writes `__init__`, `__repr__` and `==` for you. The real-time project's framework uses one for the customer each test creates.

## 2. Modules, packages and virtual environments

A **module** is a `.py` file; a **package** is a folder of modules (with an `__init__.py` file, which can be empty).

```
day17/
├── .venv/                 # this project's private Python and packages (never committed)
├── requirements.txt
├── utils/
│   ├── __init__.py
│   ├── validators.py      # is_valid_pin(), is_valid_mobile() from Day 16
│   └── data_reader.py     # today's lab
├── data/
│   └── login_cases.csv
└── main.py
```

```python
# main.py
from utils.validators import is_valid_pin
from utils import validators                 # or import the module and use validators.is_valid_pin
print(is_valid_pin("560001"))
```

### Virtual environments and pip

> 💡 **In plain words:** a virtual environment is a separate toolbox for each project, so installing a new tool for one project cannot break another.

```bash
python -m venv .venv                       # create it once per project
.venv\Scripts\activate                     # Windows (PowerShell / Command Prompt)
source .venv/bin/activate                  # macOS / Linux
pip install openpyxl pytest-playwright     # install into THIS project only
pip freeze > requirements.txt              # record exact versions
pip install -r requirements.txt            # a teammate installs the same versions
```

The prompt shows `(.venv)` when it is active. In VS Code, choose the interpreter `.venv` (Ctrl+Shift+P > "Python: Select Interpreter"). Add `.venv/` to `.gitignore`.

## 3. Exceptions

> 💡 **In plain words:** an exception is the program shouting "I can't do this!" (file missing, wrong number). Handling it is like a waiter saying "sorry, that dish is finished, can I offer this instead?" rather than the restaurant shutting down.

```python
def parse_rs(text: str) -> float | None:
    try:
        return float(text.replace("Rs", "").replace(",", "").strip())
    except ValueError:
        print(f"Could not read a price from {text!r}")
        return None
    finally:
        pass                              # 'finally' always runs: used for clean-up such as closing a browser

parse_rs("Rs 1,299.00")   # 1299.0
parse_rs("Free")          # prints the message, returns None
```

Catch **only** the errors you expect and know how to handle. A bare `except:` hides real bugs, including typos in your own code.

### Raising your own exceptions

Make failures clear and early:

```python
class CartError(Exception):
    """A ShopEasy cart rule was broken."""


def check_quantity(quantity: int, stock: int) -> None:
    if not 1 <= quantity <= 10:
        raise CartError(f"Quantity must be from 1 to 10, got {quantity}")
    if quantity > stock:
        raise CartError(f"Only {stock} left in stock, asked for {quantity}")


try:
    check_quantity(4, stock=3)
except CartError as error:
    print("Rejected:", error)            # Rejected: Only 3 left in stock, asked for 4
```

In tests, `assert` raises `AssertionError` when a check fails; Pytest (Day 23) turns that into a clear failure report.

## 4. Files and paths

### `pathlib`: paths that work on every computer

```python
from pathlib import Path

ROOT = Path(__file__).resolve().parent          # the folder of this .py file
data_file = ROOT / "data" / "login_cases.csv"   # "/" joins path parts on Windows, macOS and Linux
print(data_file.exists(), data_file.suffix, data_file.name)
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports" / "summary.txt").write_text("12 passed", encoding="utf-8")
```

Build paths from `__file__`, not from "the folder you happen to run Python in", so scripts work from anywhere.

### `with` blocks (context managers)

> 💡 **In plain words:** a `with` block is a library book with a due date that returns itself: when you leave the block, the book goes back to the shelf, even if you leave in a hurry because of an error.

```python
with open(data_file, encoding="utf-8") as f:     # the file is closed automatically afterwards
    first_line = f.readline()
```

You will see `with` everywhere in Playwright:

```python
with sync_playwright() as p:                    # start Playwright, and stop it at the end (Day 19)
    ...
with page.expect_popup() as popup_info:         # start listening for a new tab, then click (Day 22)
    page.get_by_role("link", name="Terms and conditions").click()
```

### CSV

```python
import csv

with open("data/login_cases.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))      # each row is a dict keyed by the header row
print(rows[0]["email"])
```

> ⚠️ **Common mistake:** a value with a comma must be in double quotes, or the row splits into too many columns: `"Your account is locked. Contact support."` is fine; `Sorry, locked` without quotes becomes two columns.

### JSON

```python
import json

with open("data/config.json", encoding="utf-8") as f:
    config = json.load(f)                       # JSON object -> dict, array -> list
with open("reports/result.json", "w", encoding="utf-8") as f:
    json.dump({"passed": 12, "failed": 1}, f, indent=2)
text = json.dumps({"code": "FIRST10"})          # to a string (what an API sends)
```

### Excel

```python
from openpyxl import load_workbook              # pip install openpyxl

wb = load_workbook("data/test_cases.xlsx", read_only=True)
rows = list(wb["Login"].iter_rows(values_only=True))
header, data = rows[0], rows[1:]
records = [dict(zip(header, row)) for row in data]
wb.close()
```

> ⚠️ Excel turns `560001` into a number and empty cells into `None`. Convert to text when your test needs text.

## 5. Hands-on lab (90 min)

### Part A: A `Cart` class with the ShopEasy rules (40 min)

Extend the `Cart` class from section 1 in `shop/cart.py`:

1. `add()` raises `CartError` for a quantity outside 1 to 10, or when the total quantity of one product would pass 10.
2. `remove(name)` raises `CartError` if the product is not in the cart.
3. `apply_coupon(code)`: only `FIRST10` (any upper/lower case), otherwise `CartError("This coupon code does not exist.")`.
4. `total(delivery="standard")`: subtotal minus the FIRST10 discount (10%, at most Rs 200) plus Rs 149 for express.

Then in `main.py`, check these cases and print PASS or FAIL for each:

| Case | Expected |
| --- | --- |
| Mouse 799 × 2 + Clean Code 599 | subtotal 2197 |
| Headphones 7999, FIRST10, express | total 7948 |
| Add 11 of anything | `CartError` |
| Coupon "first10" | accepted |
| Coupon "SAVE50" | `CartError` with the exact message |

### Part B: A test-data reader (40 min)

Create `data/login_cases.csv`. None of these messages contains a comma, so no quotes are needed; a message such as `Sorry, locked` would need them:

```
case,email,password,expected
valid,asha@shopeasy.test,Passw0rd!,success
wrong_password,asha@shopeasy.test,wrong,Email or password is incorrect.
locked,locked@shopeasy.test,Passw0rd!,Your account is locked. Contact support.
empty_email,,Passw0rd!,Email or password is incorrect.
```

Create `data/checkout_errors.json` with three cases (a bad phone, a bad PIN code, a missing state) as a list of objects, and `data/test_cases.xlsx` with a `Login` sheet holding the same rows as the CSV.

Write `utils/data_reader.py`:

```python
"""Read test data from CSV, JSON or Excel into a list of dictionaries."""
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
        if not rows:
            return []
        header = [str(h) for h in rows[0]]
        return [{k: ("" if v is None else str(v)) for k, v in zip(header, row)} for row in rows[1:]]
    raise ValueError(f"Unsupported file type: {suffix}")
```

Print every row of each file, and handle a missing file with `try`/`except FileNotFoundError`.

### Part C: AI review (10 min)

Ask an AI tool: "Review this data reader for bugs and edge cases. List issues only; do not rewrite the file." Decide on each suggestion (for example: an empty CSV file, a numeric PIN code from Excel, a JSON file holding a single object).

## 6. Assignment (due before Day 18)

1. Finish the `Cart` class and its checks; every rule must have a PASS and a FAIL case.
2. Add `write_results(rows, file_name)` to the data module that saves a list of dictionaries as CSV, and use it to save your Part A results.
3. Create a virtual environment for your course work, install `openpyxl` and `pytest-playwright`, and commit `requirements.txt` (not `.venv`) to a Git repository.

## 7. Quiz

<details><summary>1. What is the difference between a class and an object?</summary>

A class is a blueprint; an object is one thing created from it, with its own data.

</details>

<details><summary>2. What does `self` refer to in a method?</summary>

The object the method is called on.

</details>

<details><summary>3. Give a testing example of inheritance.</summary>

Page objects such as `LoginPage(BasePage)` reuse common code such as `open()` from a base class.

</details>

<details><summary>4. Why use a virtual environment?</summary>

Each project gets its own packages and versions, so projects cannot break each other, and `requirements.txt` lets anyone recreate the same setup.

</details>

<details><summary>5. Why avoid a bare `except:`?</summary>

It catches every error, including real bugs and typos, and hides them.

</details>

<details><summary>6. Why use `with open(...)`?</summary>

The file is closed automatically, even if an error happens inside the block.

</details>

<details><summary>7. What does `csv.DictReader` return for each row?</summary>

A dictionary keyed by the header row.

</details>

<details><summary>8. A PIN code read from Excel is `560001` (a number). Why can that break a test, and what do you do?</summary>

The test or the form expects text; comparing a number with text fails, and leading zeros would be lost. Convert with `str()` when reading.

</details>

## 8. Interview questions with model answers

<details><summary>1. Explain the OOP concepts you use in automation.</summary>

Encapsulation: page objects hide locators behind methods. Inheritance: pages extend a base page. Polymorphism: every page has `open()` with its own path. Abstraction: tests call business actions such as `apply_coupon()`, not low-level clicks.

</details>

<details><summary>2. How do you handle test data in your framework?</summary>

External files (CSV, JSON, Excel) read by one utility into lists of dictionaries, used for data-driven tests; configuration in a separate file; secrets only in environment variables; and data builders for data created during the run.

</details>

<details><summary>3. What is the difference between `except` and `finally`?</summary>

`except` runs only when a matching error happens; `finally` always runs, error or not, so it is used for clean-up such as closing a browser or deleting test data.

</details>

## 9. Recap

1. Classes bundle data and behaviour; inheritance shares common code; dataclasses hold records.
2. Modules and packages organise code; a virtual environment and `requirements.txt` make it reproducible.
3. Raise clear exceptions for broken rules; catch only what you can handle.
4. `pathlib` builds paths that work everywhere; `with` cleans up for you.
5. Test data lives in CSV, JSON and Excel files, read into lists of dictionaries.
