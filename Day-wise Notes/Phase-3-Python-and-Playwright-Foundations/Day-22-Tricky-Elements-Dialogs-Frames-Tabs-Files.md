# Day 22: Tricky Elements: Dropdowns, Dialogs, Frames, Tabs and Files

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Real applications are more than text boxes and buttons. Today you handle every element that confuses beginners: dropdowns, checkboxes and radio buttons, fields that appear only for one choice, browser pop-ups (alert, confirm, prompt), modal dialogs, pages inside pages (iframes), new tabs, the keyboard and mouse, and file uploads and downloads. ShopEasy has a real example of each, so the lab is one tour of the shop.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Dropdowns, checkboxes and radios, conditional fields, JavaScript dialogs, HTML dialogs, frames, new tabs, `<details>`, mouse and keyboard, uploads and downloads |
| Hands-on lab | 100 min | Ten tricky-element tasks on ShopEasy; extra practice on the-internet.herokuapp.com |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Select options in dropdowns, and check checkboxes and radio buttons.
2. Handle JavaScript dialogs and HTML modal dialogs, and know the difference.
3. Work inside iframes and new tabs.
4. Use the keyboard and mouse: Enter, Tab, shortcuts, hover, drag and drop.
5. Upload files (from disk or made in memory) and check downloaded files.

**Before you start.** Day 21 done. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** An insurance company's claim form has a policy-type dropdown, a "same as home address" checkbox, a document upload, a payment step inside a bank's iframe, a confirmation pop-up and a PDF download. Its old test suite skipped every one of those steps "because they are hard to automate", which is exactly where the production bugs were. Each takes one or two lines in Playwright once you know how.

## 1. Dropdowns

A native `<select>`:

```python
sort = page.get_by_label("Sort by")
sort.select_option("price_asc")                       # by value
sort.select_option(label="Price (low to high)")       # by visible text
sort.select_option(index=2)                           # by position (0 = first option)
page.locator("#colours").select_option(["red", "blue"])   # several, in a multi-select
expect(sort).to_have_value("price_asc")
expect(page.get_by_label("State")).to_have_value("")  # "Choose a state" is selected at first
```

A **custom** dropdown (a `<div>` that looks like one, common in React apps) has no `<select>`: click it open, then click the option.

```python
page.get_by_role("combobox", name="Country").click()
page.get_by_role("option", name="India").click()
```

## 2. Checkboxes and radio buttons

```python
final_sale = page.get_by_label("Final Sale (no returns)")      # admin product form
final_sale.check()                 # does nothing if already checked
final_sale.uncheck()
final_sale.set_checked(True)       # useful with test data: set_checked(row["final_sale"])
expect(final_sale).to_be_checked()
page.get_by_role("radio", name="Cash on delivery").check()      # checkout payment
expect(page.get_by_role("radio", checked=True)).to_have_accessible_name("Cash on delivery")
```

## 3. Dialogs: alert, confirm and prompt

> 💡 **In plain words:** a JavaScript dialog is a doorbell. You cannot answer the door before it rings, so you tell Playwright in advance: "when it rings, open the door" (accept) or "ignore it" (dismiss).

**By default, Playwright dismisses every dialog automatically**, so the test is never stuck. To check the message or to accept, register a handler **before** the click that opens the dialog:

```python
def handle(dialog):
    print(dialog.type, dialog.message)    # "confirm", "Remove Clean Code from your cart?"
    dialog.accept()                       # OK;  dialog.dismiss() = Cancel
                                          # prompt: dialog.accept("Asha") types the answer

page.once("dialog", handle)               # once: only for the next dialog
page.get_by_role("button", name="Remove Clean Code").click()   # ShopEasy asks "Remove Clean Code from your cart?"
expect(page.get_by_test_id("cart-row")).to_have_count(1)
```

`page.on("dialog", handle)` keeps handling every dialog until you remove it with `page.remove_listener("dialog", handle)`. One-line version: `page.once("dialog", lambda dialog: dialog.accept())`.

## 4. HTML dialogs are different

A JavaScript dialog (`alert`, `confirm`, `prompt`) is a browser pop-up: you handle it with `page.on("dialog")`. Many apps instead show their own **modal dialog**: a normal part of the page (`<dialog>` or `role="dialog"`) drawn over everything else. ShopEasy's admin "Add product" form is one. Treat it like any other element:

```python
page.get_by_role("button", name="Add product").click()
form = page.get_by_role("dialog")
expect(form).to_be_visible()
form.get_by_label("Name").fill("Phone Stand")             # look for fields INSIDE the dialog
form.get_by_role("button", name="Cancel").click()
expect(form).to_be_hidden()
```

| | JavaScript dialog | HTML dialog |
| --- | --- | --- |
| Looks like | The browser's own grey box | The site's own styled box |
| Find it with | `page.on("dialog", ...)` / `page.once(...)` | `page.get_by_role("dialog")` |
| Answer with | `dialog.accept()` / `dialog.dismiss()` | Click its buttons |
| If you do nothing | Playwright dismisses it | It stays open and covers the page |

### Fields that appear for one choice, and `<details>`

At ShopEasy's checkout, choosing a payment method shows only that method's fields. Check both sides:

```python
page.get_by_role("radio", name="Net banking").check()
expect(page.get_by_label("Bank", exact=True)).to_be_visible()
expect(page.get_by_label("UPI ID")).to_be_hidden()
```

FAQ answers in `<details>` are hidden until the `<summary>` is clicked:

```python
faq = page.locator("details").filter(has_text="Which coupons can I use?")
faq.locator("summary").click()
expect(faq).to_have_attribute("open", "")
```

## 5. Frames (iframes)

A frame is a page inside a page: payment forms, maps, chat widgets and rich-text editors often live in one. Point at the frame with `frame_locator`, then find elements inside it. There is no switching in and out.

```python
editor = page.frame_locator("#mce_0_ifr")
expect(editor.locator("body")).to_contain_text("Your content goes here.")

# frames inside frames: chain them
middle = page.frame_locator("frame[name='frame-top']").frame_locator("frame[name='frame-middle']")
expect(middle.locator("#content")).to_have_text("MIDDLE")

page.get_by_role("heading").first      # the main page is still right here
```

## 6. New tabs and pop-up windows

Start listening, do the click, then take the new tab:

```python
with page.expect_popup() as popup_info:              # a tab opened by this page
    page.get_by_role("link", name="Click Here").click()
new_tab = popup_info.value
new_tab.wait_for_load_state()
expect(new_tab.locator("h3")).to_have_text("New Window")
new_tab.close()
expect(page.locator("h3")).to_have_text("Opening a new window")   # the first tab, untouched

page.context.pages                                   # every open tab in this context
second = page.context.new_page()                     # open a new tab yourself
```

Each tab is a separate `Page` object, so you never "switch": you just use the variable for the tab you want.

## 7. Mouse and keyboard

```python
page.locator(".figure").first.hover()                    # menus and captions that appear on hover
page.get_by_text("Double-click me").dblclick()
page.get_by_text("Item").click(button="right")           # right-click (context menu)
page.locator("#column-a").drag_to(page.locator("#column-b"))
page.keyboard.press("Tab")
page.keyboard.press("Control+A")                         # Meta+A on macOS
page.get_by_label("Search").press("Enter")
page.get_by_label("Search").press_sequentially("lapt", delay=100)   # key by key, for autocomplete
```

## 8. Uploading and downloading files

```python
# upload: set the file on the <input type="file">, no file dialog needed
page.locator("#file-upload").set_input_files("data/invoice.pdf")
page.locator("#file-upload").set_input_files(["a.png", "b.png"])          # several files
page.locator("#file-upload").set_input_files(
    {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"made in memory"})
page.locator("#file-upload").set_input_files([])                          # clear

# when the page opens a file chooser from a normal button
with page.expect_file_chooser() as chooser_info:
    page.get_by_role("button", name="Attach").click()
chooser_info.value.set_files("data/invoice.pdf")

# download: wait for the download that a click starts
with page.expect_download() as download_info:
    page.get_by_role("link", name="report.csv").click()
download = download_info.value
download.save_as(f"downloads/{download.suggested_filename}")
```

Then check the file itself: its name, that it is not empty, and for CSV or JSON, its content (with the Day 17 data reader).

## 9. Hands-on lab: a tour of tricky elements (100 min)

Start ShopEasy fresh (`python -m shopeasy_app --reset`). In one script, log in as Asha and do each task with a check:

| # | Task | Check |
| --- | --- | --- |
| 1 | Sort products by "Price (high to low)" | The dropdown's value is `price_desc`; the first product is the headphones |
| 2 | Add Wireless Mouse and Clean Code; in the cart, choose Express | Express is checked; delivery is Rs 149.00 |
| 3 | Remove Clean Code: first answer **Cancel**, then **OK** | 2 rows, then 1 row; print the dialog's message |
| 4 | At checkout, choose Net banking and pick ICICI Bank | The bank list is visible; the UPI ID box is hidden |
| 5 | Ask the help assistant (iframe) about returns | Its answer mentions 14 days |
| 6 | Open the FAQ "Which coupons can I use?" | The answer becomes visible |
| 7 | Open the terms in a new tab | The new tab's heading; the help page did not move |
| 8 | Upload a PNG profile photo made in memory, then a PDF | "Profile photo updated.", then "Upload a PNG or JPG image." |
| 9 | Place the order, then download the orders CSV | Read the file: one row with your order number and total |
| 10 | As the admin, open the Add product dialog, tick Final Sale, cancel | The dialog is visible, the box is checked, then the dialog is gone |

Log in with the **keyboard**: fill the password, then press Enter instead of clicking.

<details><summary>Answer: the complete script</summary>

```python
"""Day 22 lab answer: every kind of tricky element, on ShopEasy (http://127.0.0.1:8000)."""
import csv
import io
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8000"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 200          # a tiny file with a PNG signature


def log_in(page, email, password="Passw0rd!"):
    page.goto(f"{BASE}/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.keyboard.press("Enter")                      # keyboard: submit the form with Enter
    expect(page.get_by_test_id("user-name")).to_be_visible()


with sync_playwright() as p:
    p.request.new_context().post(f"{BASE}/api/test/reset")
    browser = p.chromium.launch()
    page = browser.new_page()
    log_in(page, "asha@shopeasy.test")

    # 1. Dropdown (<select>): choose by visible text, check by value
    page.goto(f"{BASE}/products")
    sort = page.get_by_label("Sort by")
    sort.select_option(label="Price (high to low)")
    expect(sort).to_have_value("price_desc")
    expect(page.get_by_test_id("product-name").first).to_have_text("Noise Cancelling Headphones")
    print("1. dropdown: most expensive first")

    # 2. Add two products, then radio buttons (delivery) in the cart
    for name in ["Wireless Mouse", "Clean Code"]:
        page.get_by_label("Search products").fill(name)
        page.get_by_role("button", name="Search").click()
        expect(page.get_by_test_id("product-card")).to_have_count(1)
        page.get_by_role("button", name="Add to cart").click()
        expect(page.get_by_test_id("toast")).to_contain_text(name)
    page.goto(f"{BASE}/cart")
    express = page.get_by_label("Express")
    express.check()
    expect(express).to_be_checked()
    expect(page.get_by_test_id("summary-delivery")).to_have_text("Rs 149.00")
    print("2. radio: express delivery chosen")

    # 3. JavaScript confirm dialog: first say Cancel, then OK
    seen = []
    page.once("dialog", lambda d: (seen.append(d.message), d.dismiss()))
    page.get_by_role("button", name="Remove Clean Code").click()
    expect(page.get_by_test_id("cart-row")).to_have_count(2)        # Cancel: nothing removed
    page.once("dialog", lambda d: (seen.append(d.message), d.accept()))
    page.get_by_role("button", name="Remove Clean Code").click()
    expect(page.get_by_test_id("cart-row")).to_have_count(1)        # OK: removed
    print("3. confirm dialog said:", seen[0])

    # 4. Conditional fields: choosing a payment radio shows its own fields
    page.goto(f"{BASE}/checkout")
    page.get_by_role("radio", name="Net banking").check()
    expect(page.get_by_label("Bank", exact=True)).to_be_visible()
    expect(page.get_by_label("UPI ID")).to_be_hidden()
    page.get_by_label("Bank", exact=True).select_option("ICICI Bank")
    print("4. net banking fields shown, bank chosen")

    # 5. A frame: the help assistant lives in an <iframe>
    page.goto(f"{BASE}/help")
    assistant = page.frame_locator("iframe[title='Help assistant']")
    assistant.get_by_label("Your question").fill("How do returns work?")
    assistant.get_by_role("button", name="Ask").click()
    expect(assistant.get_by_test_id("widget-answer")).to_contain_text("within 14 days")
    print("5. frame: the assistant answered")

    # 6. <details> sections: closed until clicked
    faq = page.locator("details").filter(has_text="Which coupons can I use?")
    expect(faq.get_by_text("FIRST10 gives 10 percent")).to_be_hidden()
    faq.locator("summary").click()
    expect(faq.get_by_text("FIRST10 gives 10 percent")).to_be_visible()
    print("6. details: FAQ opened")

    # 7. A new tab
    with page.expect_popup() as popup_info:
        page.get_by_role("link", name="Terms and conditions").click()
    terms = popup_info.value
    expect(terms.get_by_role("heading", level=1)).to_have_text("Terms and conditions")
    terms.close()
    expect(page).to_have_title("Help | ShopEasy")
    print("7. new tab: terms checked and closed")

    # 8. Upload a file (made in memory), then a wrong file type
    page.goto(f"{BASE}/profile")
    page.get_by_label("Profile photo").set_input_files({"name": "me.png", "mimeType": "image/png", "buffer": PNG})
    page.get_by_role("button", name="Upload").click()
    expect(page.get_by_test_id("upload-message")).to_have_text("Profile photo updated.")
    page.get_by_label("Profile photo").set_input_files({"name": "cv.pdf", "mimeType": "application/pdf", "buffer": b"%PDF"})
    page.get_by_role("button", name="Upload").click()
    expect(page.get_by_test_id("upload-message")).to_have_text("Upload a PNG or JPG image.")
    print("8. upload: PNG accepted, PDF refused")

    # 9. Place an order, then download the orders CSV and read it
    page.goto(f"{BASE}/checkout")
    for label, value in [("Full name", "Asha Rao"), ("Mobile number", "9876543210"), ("Address", "12 MG Road"),
                         ("City", "Bengaluru"), ("PIN code", "560001"), ("UPI ID", "asha@okbank")]:
        page.get_by_label(label, exact=True).fill(value)
    page.get_by_label("State").select_option("Karnataka")
    page.get_by_role("button", name="Place order").click()
    expect(page.get_by_test_id("order-confirmation")).to_be_visible()
    page.goto(f"{BASE}/orders")
    with page.expect_download() as download_info:
        page.get_by_test_id("export-orders").click()
    download = download_info.value
    rows = list(csv.DictReader(io.StringIO(Path(download.path()).read_text(encoding="utf-8"))))   # read and close the file
    print("9. download:", download.suggested_filename, rows[0]["order_number"], rows[0]["total"])

    # 10. An HTML <dialog> (not a JavaScript pop-up): the admin's product form
    admin = browser.new_page()
    log_in(admin, "admin@shopeasy.test", "Admin@123")
    admin.goto(f"{BASE}/admin")
    admin.get_by_role("button", name="Add product").click()
    form = admin.get_by_role("dialog")
    expect(form).to_be_visible()
    form.get_by_label("Final Sale (no returns)").check()
    expect(form.get_by_label("Final Sale (no returns)")).to_be_checked()
    form.get_by_role("button", name="Cancel").click()
    expect(form).to_be_hidden()
    print("10. HTML dialog opened, checkbox ticked, dialog closed")
    browser.close()
```

Output on a fresh ShopEasy:

```
1. dropdown: most expensive first
2. radio: express delivery chosen
3. confirm dialog said: Remove Clean Code from your cart?
4. net banking fields shown, bank chosen
5. frame: the assistant answered
6. details: FAQ opened
7. new tab: terms checked and closed
8. upload: PNG accepted, PDF refused
9. download: shopeasy-orders.csv SE-10001 948.00
10. HTML dialog opened, checkbox ticked, dialog closed
```

</details>

### Extra practice on the-internet.herokuapp.com

`/javascript_alerts` (all three dialog types, including a prompt you answer with `dialog.accept("Asha")`), `/nested_frames` (frames inside frames: chain `frame_locator`), `/windows` (a new window), `/hovers` (captions that appear on hover), `/drag_and_drop`, `/key_presses`, `/upload` and `/download`.

## 10. Assignment (due before Day 23)

1. Add to your lab script: change a quantity in the cart with the quantity dropdown, and check the line total.
2. On `/javascript_alerts`, handle the prompt with your name and check the result text; then delete your handler and explain what Playwright does with the dialog.
3. Write down, for each element type of today, the one line of code you would use and the check that proves it worked.

## 11. Quiz

<details><summary>1. How do you choose a dropdown option by its visible text?</summary>

`select_option(label="Price (high to low)")`; by value: `select_option("price_desc")`.

</details>

<details><summary>2. What happens to a JavaScript dialog if your test has no handler?</summary>

Playwright dismisses it automatically, so the test is not stuck, but you cannot check its message or accept it.

</details>

<details><summary>3. Why must the dialog handler be registered before the click?</summary>

The dialog opens during the click. A handler added afterwards is too late.

</details>

<details><summary>4. How is ShopEasy's admin "Add product" box different from a confirm dialog?</summary>

It is an HTML dialog, part of the page: find it with `get_by_role("dialog")` and click its buttons. A confirm dialog is a browser pop-up handled with `page.on("dialog")`.

</details>

<details><summary>5. How do you type into a box inside an iframe?</summary>

`page.frame_locator("iframe[title='Help assistant']").get_by_label("Your question").fill(...)`; no switching back is needed.

</details>

<details><summary>6. How do you get hold of a tab opened by a click?</summary>

`with page.expect_popup() as info:` around the click; `info.value` is the new page.

</details>

<details><summary>7. How do you upload a file without a file on disk?</summary>

`set_input_files({"name": "me.png", "mimeType": "image/png", "buffer": b"..."})`.

</details>

<details><summary>8. How do you check the content of a downloaded file?</summary>

Wrap the click in `with page.expect_download() as info:`, then read `info.value.path()` (or `save_as(...)` first) and check its content.

</details>

## 12. Interview questions with model answers

<details><summary>1. How do you handle an element inside an iframe?</summary>

With `page.frame_locator(...)`, chained for nested frames, then normal locators inside it. Assertions on frame elements auto-wait like any other.

</details>

<details><summary>2. How do you test a file download?</summary>

Start `expect_download` before the click, take the download, check its suggested file name, then open the file and check its content (rows, columns, totals), not just that it exists.

</details>

<details><summary>3. How do you handle a "Are you sure?" pop-up?</summary>

If it is a browser dialog, register `page.once("dialog", ...)` before the click, check `dialog.message`, then accept or dismiss, and check both outcomes. If it is an HTML modal, find it by `role="dialog"` and click its buttons.

</details>

## 13. Recap

1. Dropdowns: `select_option` by value, label or index; check with `to_have_value`.
2. Checkboxes and radios: `check`, `uncheck`, `set_checked`; check with `to_be_checked`.
3. JavaScript dialogs: register first, then accept or dismiss; HTML dialogs are page elements.
4. Frames: `frame_locator`; tabs: `expect_popup`; no switching.
5. Files: `set_input_files` to upload, `expect_download` to download, then check the content.
