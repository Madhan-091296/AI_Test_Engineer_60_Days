# Day 15: Python Basics: Variables, Strings, Conditions and Loops

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Automation starts with a programming language, and Python is the easiest to learn and the most used for testing and AI. Today you write your first programs: you store values in variables, work with text, make decisions with `if`, and repeat work with loops. Every example is a small testing task, so you see from the first hour why a tester needs code.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | Setup, running code, variables and types, numbers, strings, input and output, conditions, loops, reading errors |
| Hands-on lab | 90 min | Four testing scripts: boundary values, price checks, mobile-number validation, a result summary |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Install Python and VS Code, and run a script and the interactive shell.
2. Use variables and the basic data types, and convert between them.
3. Work with text: length, search, slicing, splitting, formatting.
4. Make decisions with `if`, `elif`, `else` and combine conditions with `and`, `or`, `not`.
5. Repeat work with `for` and `while` loops, and read Python's error messages.

**Before you start.** Install Python 3.10 or later (https://www.python.org/downloads; on Windows tick "Add python.exe to PATH") and VS Code with the Python extension.

## At work: where today's skill is used

> 🏢 **At work.** Every morning a tester at a mobile-recharge company spends 40 minutes copying test results from a report into a spreadsheet and counting passes and fails. A 20-line Python script does it in two seconds, every day, without mistakes. You do not need to become a developer: a little Python turns boring, repeated work into one command, and it is the language of the automation you write from Day 19.

## 1. Setup and your first program

Check the install in a terminal (Command Prompt, PowerShell or Terminal):

```bash
python --version          # Python 3.12.4 (any 3.10 or later is fine)
```

On some Macs and Linux machines the command is `python3`.

Make a folder `day15`, open it in VS Code (File > Open Folder) and create `hello.py`:

```python
print("Hello, tester!")
print("2 + 3 =", 2 + 3)
```

Run it in the VS Code terminal with `python hello.py`, or with the ▶ Run button. Output:

```
Hello, tester!
2 + 3 = 5
```

**The interactive shell.** Type `python` and press Enter. You get a `>>>` prompt where every line runs at once: perfect for trying something small. Type `exit()` to leave.

```
>>> 799 * 3
2397
>>> "mouse".upper()
'MOUSE'
```

**Comments** start with `#`. Python ignores them; people read them.

```python
# Price of one Wireless Mouse in rupees
price = 799
```

## 2. Variables and data types

![Python data types](../images/d16-data-types.svg)

> 💡 **In plain words:** a variable is a labelled box. You put something in it (`price = 799`) and use the label later. The **data type** is what kind of thing is in the box: a number, some text, true or false.

```python
product = "Wireless Mouse"      # str: text, in quotes
quantity = 3                    # int: whole number
price = 799.00                  # float: number with a decimal point
in_stock = True                 # bool: True or False
coupon = None                   # NoneType: "no value yet"

print(type(price))              # <class 'float'>
```

Rules for names: letters, digits and `_`, not starting with a digit, no spaces. Use clear `snake_case` names: `order_total`, not `x` or `OrderTotal`.

### Numbers

```python
subtotal = 799 * 3              # 2397
discount = subtotal * 10 / 100  # 239.7  (/ always gives a float)
pages = 12 // 8                 # 1      (// whole-number division)
left_over = 12 % 8              # 4      (% remainder: 12 products, 8 per page -> 4 on page 2)
square = 2 ** 3                 # 8      (power)
print(round(239.7456, 2))       # 239.75
```

> ⚠️ **Common mistake: comparing decimals.** `0.1 + 0.2 == 0.3` is `False` in Python (and in every language), because computers store decimals approximately. For money, round first: `round(0.1 + 0.2, 2) == 0.3` is `True`.

### Converting between types

Web pages and files give you **text**, even for numbers. Converting is an everyday testing task:

```python
price_text = "Rs 1,299.00"                          # what the page shows
price = float(price_text.replace("Rs", "").replace(",", "").strip())   # 1299.0
quantity = int("3")                                 # 3
label = str(42) + " items"                          # "42 items"
print(bool(""), bool("hi"), bool(0), bool(5))       # False True False True
```

`int("abc")` stops the program with `ValueError`: the text is not a number (Day 17 shows how to handle that).

## 3. Strings (text)

```python
message = "Email or password is incorrect."

print(len(message))                     # 31: number of characters
print(message.upper())                  # EMAIL OR PASSWORD IS INCORRECT.
print("password" in message)            # True: does it contain this text?
print(message.startswith("Email"))      # True
print(message.endswith("."))            # True
print(message.replace("incorrect", "wrong"))
print("  Asha  ".strip())               # "Asha": removes spaces at both ends
print("SE-10001".split("-"))            # ['SE', '10001']
print("Rs 7,999.00".count(","))         # 1
```

### Indexes and slices

Each character has a position, starting at **0**. Negative numbers count from the end.

```python
order = "SE-10001"
print(order[0])        # S
print(order[-1])       # 1  (last character)
print(order[3:])       # 10001  (from position 3 to the end)
print(order[:2])       # SE     (up to, not including, position 2)
```

### f-strings: building text from values

```python
name, total = "Asha", 7948
print(f"Thank you {name}! You paid Rs {total:,.2f}.")   # Thank you Asha! You paid Rs 7,948.00.
```

`{total:,.2f}` means: thousands separator, two decimals. You will build expected messages like this in tests.

## 4. Input and output

```python
pin = input("Enter a PIN code: ")       # always returns TEXT, even if you type digits
print("You typed", pin, "which has", len(pin), "characters")
```

## 5. Conditions: making decisions

> 💡 **In plain words:** a condition is a fork in the road: if the price is under Rs 5,000, cash on delivery is allowed; otherwise it is not.

```python
total = 5200

if total < 5000:
    print("Cash on delivery is available")
elif total < 10000:
    print("Pay online; cash on delivery is only for orders under Rs 5,000")
else:
    print("Pay online; large order: manual fraud check")
```

- The lines inside a branch are **indented** (4 spaces). Indentation is not decoration in Python: it decides which lines belong to the `if`.
- Comparison operators: `==` equal, `!=` not equal, `<`, `<=`, `>`, `>=`.
- Combine conditions with `and`, `or`, `not`:

```python
age, has_id = 17, True
if age >= 18 and has_id:
    print("Can register")
else:
    print("Cannot register")

pin = "560001"
if len(pin) == 6 and pin.isdigit() and not pin.startswith("0"):
    print("Valid PIN code")
```

> ⚠️ **Common mistake:** `=` stores a value, `==` compares. `if total = 5000:` is a syntax error.

## 6. Loops: repeating work

### `for`: once per item

```python
prices = [799, 3499, 7999]
for price in prices:
    print(f"Rs {price:,}")

for page in range(1, 4):        # 1, 2, 3  (range stops BEFORE the second number)
    print("Checking page", page)
```

### `while`: as long as something is true

```python
attempts = 0
while attempts < 5:
    attempts += 1               # the same as attempts = attempts + 1
    print("Wrong password, attempt", attempts)
print("Account locked")         # the ShopEasy rule: locked after 5 wrong passwords
```

`break` leaves a loop early; `continue` skips to the next round:

```python
for code in ["SAVE50", "", "FIRST10", "WELCOME"]:
    if code == "":
        continue                # skip empty entries
    if code == "FIRST10":
        print("Found the valid coupon")
        break                   # stop looking
```

> ⚠️ **Common mistake:** a `while` loop whose condition never becomes false runs forever. Press Ctrl+C to stop it, then make sure something inside the loop changes the condition.

## 7. Reading Python's error messages

Errors are normal; reading them quickly is a skill. Read the **last line first**:

```
Traceback (most recent call last):
  File "prices.py", line 3, in <module>
    total = price * "3"
TypeError: can't multiply sequence by non-int of type 'str'
```

| Error | Usual cause |
| --- | --- |
| `SyntaxError` | A typo in the code: missing `:`, quote or bracket |
| `IndentationError` | Wrong spaces at the start of a line |
| `NameError: name 'totl' is not defined` | A misspelt variable name |
| `TypeError` | Mixing types, such as number times text |
| `ValueError` | The right type with a wrong value, such as `int("abc")` |

## 8. Using AI to learn code

AI tools are excellent teachers if you ask well:

```
Explain this Python code line by line for a beginner tester. For each line, say what it does
and give the value of every variable after it runs:
<paste code>
```

Then **check the explanation by running the code**: AI can be confidently wrong about what a line prints. Also ask "What would break this code?" and test the answers.

## 9. Hands-on lab (90 min)

Create one file per script in `day15/`.

### Script 1: Boundary value generator (20 min)

The ShopEasy cart allows a quantity from 1 to 10. Print the values a tester must try (Day 3: boundary values) and whether each is valid.

```python
minimum, maximum = 1, 10
for value in [minimum - 1, minimum, minimum + 1, maximum - 1, maximum, maximum + 1]:
    status = "valid" if minimum <= value <= maximum else "invalid"
    print(f"quantity {value:>2}: {status}")
```

Expected output: 0 and 11 invalid, the other four valid. Change it for an age field of 18 to 60.

### Script 2: Is the price list sorted? (20 min)

```python
shown = ["Rs 299.00", "Rs 449.00", "Rs 499.00", "Rs 1,299.00", "Rs 799.00"]
prices = []
for text in shown:
    prices.append(float(text.replace("Rs", "").replace(",", "")))
print(prices)
if prices == sorted(prices):
    print("PASS: sorted low to high")
else:
    print("FAIL: not sorted. Expected", sorted(prices))
```

Which product is out of place? This is exactly how you will test "sort by price" with Playwright.

### Script 3: Validate a mobile number (25 min)

ShopEasy rule: 10 digits, starting with 6, 7, 8 or 9. Print a clear reason for every rejection.

```python
for number in ["9876543210", "5876543210", "98765", "98765abcde", "", "98765 43210"]:
    if len(number) != 10:
        verdict = "Reject: must be 10 digits"
    elif not number.isdigit():
        verdict = "Reject: digits only"
    elif number[0] not in "6789":
        verdict = "Reject: must start with 6, 7, 8 or 9"
    else:
        verdict = "Accept"
    print(f"{number!r:15} -> {verdict}")
```

Add two test values of your own that should be rejected for different reasons.

### Script 4: Test result summary (25 min)

```python
results = ["pass", "pass", "fail", "pass", "blocked", "fail", "pass", "pass"]
passed = results.count("pass")
failed = results.count("fail")
blocked = results.count("blocked")
executed = passed + failed
print(f"Executed {executed}, passed {passed}, failed {failed}, blocked {blocked}")
print(f"Pass rate: {passed / executed * 100:.1f}%")
```

Then ask an AI tool to explain your Script 3 line by line, and check its explanation by running the script.

## 10. Assignment (due before Day 16)

1. Write `pin_check.py`: ask for a PIN code with `input()` and print whether it is valid (6 digits, not starting with 0) and why not.
2. Write `discount.py`: for subtotals 500, 1999, 2000 and 5000, print the FIRST10 discount (10%, at most Rs 200) and the total. Check the 2000 and 5000 cases by hand.
3. Write a `while` loop that simulates the 5-attempt login lockout, printing "Attempt N failed" and finally "Account locked".

## 11. Quiz

<details><summary>1. What is the type of `"799"`, and how do you turn it into a number?</summary>

`str` (text). `int("799")` or `float("799")`.

</details>

<details><summary>2. What does `"SE-10001"[3:]` give?</summary>

`"10001"`.

</details>

<details><summary>3. What is the difference between `=` and `==`?</summary>

`=` stores a value in a variable; `==` compares two values and gives `True` or `False`.

</details>

<details><summary>4. What does `range(1, 4)` produce?</summary>

1, 2 and 3. The end value is not included.

</details>

<details><summary>5. Why is `0.1 + 0.2 == 0.3` False, and how do you compare money?</summary>

Decimals are stored approximately. Round before comparing: `round(a, 2) == round(b, 2)`.

</details>

<details><summary>6. What does `input()` always return?</summary>

Text (`str`), even when the user types digits.

</details>

<details><summary>7. When do you use `break` and `continue`?</summary>

`break` leaves the loop completely; `continue` skips the rest of this round and goes to the next.

</details>

<details><summary>8. Which line of an error message do you read first?</summary>

The last line: the error type and message. Then the line number above it.

</details>

## 12. Interview questions with model answers

<details><summary>1. Why is Python popular for test automation?</summary>

Simple, readable syntax; strong libraries (Playwright, Pytest, Requests); fast to write; and it is the main language for AI and data tools, which matters more and more for testers.

</details>

<details><summary>2. What are Python's basic data types?</summary>

`int`, `float`, `str`, `bool` and `None`, plus the collections `list`, `tuple`, `dict` and `set` (Day 16).

</details>

<details><summary>3. How do you check that a list of prices shown on a page is sorted?</summary>

Turn the texts into numbers, then compare the list with `sorted(list)` (or `sorted(list, reverse=True)` for high to low).

</details>

<details><summary>4. What is the difference between a `for` loop and a `while` loop?</summary>

`for` repeats once per item of a sequence (a known number of times); `while` repeats as long as a condition stays true (an unknown number of times).

</details>

## 13. Recap

1. A variable is a labelled box; its type is text, whole number, decimal, true/false or nothing.
2. Pages give you text: convert to numbers before calculating, and round money before comparing.
3. Strings have tools for searching, slicing, splitting and formatting (f-strings).
4. `if`/`elif`/`else` decide; indentation decides what belongs to each branch.
5. `for` and `while` repeat work; read errors from the last line up.
