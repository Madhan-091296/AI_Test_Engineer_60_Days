"""Day 20 lab answer: every locator with the number of elements it must match on ShopEasy."""
import re

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8000"


def check(page, description, locator, expected):
    count = locator.count()
    status = "PASS" if count == expected else "FAIL"
    print(f"{status}  {description:<55} expected {expected}, found {count}")
    return status == "PASS"


with sync_playwright() as p:
    api = p.request.new_context(base_url=BASE)
    try:
        api.get("/api/health")                         # fail early with a clear message
    except Exception:
        raise SystemExit("ShopEasy is not running: start it with python -m shopeasy_app --reset")
    api.post("/api/test/reset")                        # fresh seed data: the run must not depend on earlier runs
    api.dispose()
    browser = p.chromium.launch()
    page = browser.new_page()
    results = []

    page.goto(f"{BASE}/login")
    results += [
        check(page, "Email box by label", page.get_by_label("Email"), 1),
        check(page, "Password box by label", page.get_by_label("Password"), 1),
        check(page, "Log in button by role", page.get_by_role("button", name="Log in"), 1),
        check(page, "link whose name CONTAINS 'Log' (substring match)", page.get_by_role("link", name="Log"), 1),
        check(page, "heading level 1", page.get_by_role("heading", level=1), 1),
        check(page, "Practice accounts summary by text", page.get_by_text("Practice accounts"), 1),
        check(page, "Register link by exact name", page.get_by_role("link", name="Register", exact=True), 1),
    ]
    page.get_by_label("Email").fill("asha@shopeasy.test")
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("product-card")).to_have_count(8)

    cards = page.get_by_test_id("product-card")
    # page 1 of the list (sorted by name): Ceramic Coffee Mug ... Rain Jacket
    results += [
        check(page, "all product cards", cards, 8),
        check(page, "all 'Add to cart' buttons", page.get_by_role("button", name="Add to cart"), 8),
        check(page, "card filtered by text", cards.filter(has_text="Clean Code"), 1),
        check(page, "card filtered by its heading (has=)", cards.filter(has=page.get_by_role("heading", name="Clean Code", exact=True)), 1),
        check(page, "button inside one card (chaining)", cards.filter(has_text="Desk Lamp").get_by_role("button"), 1),
        check(page, "first card (.first)", cards.first, 1),
        check(page, "third card (.nth(2))", cards.nth(2), 1),
        check(page, "product names by test id", page.get_by_test_id("product-name"), 8),
        check(page, "headings matching mug or lamp (regex, any case)", page.get_by_role("heading", name=re.compile("mug|lamp", re.I)), 2),
        check(page, "search box by role", page.get_by_role("searchbox", name="Search products"), 1),
        check(page, "sort dropdown by role combobox", page.get_by_role("combobox", name="Sort by"), 1),
        check(page, "search box by placeholder", page.get_by_placeholder("Search by name"), 1),
        check(page, "cart link OR login link (or_)", page.get_by_test_id("cart-link").or_(page.get_by_role("link", name="Log in")), 1),
        check(page, "CSS: cards via class", page.locator(".product-card"), 8),
    ]
    page.get_by_role("button", name="Next").click()
    expect(page.get_by_test_id("page-info")).to_have_text("Page 2 of 2")
    # page 2: Steel Water Bottle, The Pragmatic Programmer, USB-C Charger 65W, Wireless Mouse
    results += [
        check(page, "cards on page 2", cards, 4),
        check(page, "cards WITHOUT 'In stock' (has_not_text)", cards.filter(has_not_text="In stock"), 2),
        check(page, "cards marked Final Sale", cards.filter(has_text="Final Sale"), 1),
        check(page, "enabled Add to cart buttons (and_)", page.get_by_role("button", name="Add to cart").and_(page.locator(":enabled")), 3),
        check(page, "disabled Add to cart buttons", page.get_by_role("button", name="Add to cart", disabled=True), 1),
        check(page, "XPath: add button in Wireless Mouse card", page.locator("//h2[text()='Wireless Mouse']/ancestor::li//button"), 1),
    ]
    print(cards.filter(has_not_text="In stock").get_by_test_id("product-name").all_inner_texts())
    page.goto(f"{BASE}/checkout")  # redirects to /cart (empty cart)
    # count() does NOT wait: the cart is drawn after an API call, so wait for it first
    expect(page.get_by_test_id("cart-empty")).to_be_visible()
    results.append(check(page, "empty cart message by text", page.get_by_text("Your cart is empty."), 1))
    page.goto(f"{BASE}/products/1")
    page.get_by_role("button", name="Add to cart").click()
    expect(page.get_by_test_id("cart-badge")).to_have_text("1")
    page.goto(f"{BASE}/checkout")
    results += [
        check(page, "UPI radio by role", page.get_by_role("radio", name="UPI"), 1),
        check(page, "get_by_label('UPI'): strict-mode trap", page.get_by_label("UPI"), 2),
        check(page, "get_by_label('Bank'): trap with Net banking", page.get_by_label("Bank"), 2),
        check(page, "get_by_label('Bank', exact=True)", page.get_by_label("Bank", exact=True), 1),
        check(page, "all radio buttons for payment", page.get_by_role("radio"), 4),
        check(page, "checked radio (checked=True)", page.get_by_role("radio", checked=True), 1),
    ]
    page.goto(f"{BASE}/help")
    frame = page.frame_locator("iframe[title='Help assistant']")
    results.append(check(page, "box inside the help iframe", frame.get_by_label("Your question"), 1))
    print(f"\n{sum(results)} of {len(results)} locators PASS")
    browser.close()
