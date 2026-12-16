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
