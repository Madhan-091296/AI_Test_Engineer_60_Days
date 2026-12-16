"""Day 40: security checks a tester can automate on ShopEasy (only ever on systems you may test)."""
import uuid

from playwright.sync_api import Page, expect


def new_token(page: Page) -> str:
    email = f"sec.{uuid.uuid4().hex[:8]}@shopeasy.test"
    page.request.post("/api/auth/register", data={"name": "Sec Tester", "email": email, "password": "Passw0rd!"})
    return page.request.post("/api/auth/login", data={"email": email, "password": "Passw0rd!"}).json()["token"]


def test_security_headers(page: Page):
    """A05 Misconfiguration: ShopEasy sends these protective headers on every response."""
    headers = page.request.get("/products").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "SAMEORIGIN"
    assert headers["referrer-policy"] == "same-origin"


def test_session_cookie_flags(page: Page):
    """A07: JavaScript cannot read the login cookie (HttpOnly) and other sites do not send it (SameSite=Lax).
    'Secure' is off because the practice shop runs on plain http; on a real https site it must be on.
    Log in through the FORM: a cookie a test adds itself (add_cookies) would only show the test's own flags."""
    email = f"sec.{uuid.uuid4().hex[:8]}@shopeasy.test"
    page.request.post("/api/auth/register", data={"name": "Sec Tester", "email": email, "password": "Passw0rd!"})
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill("Passw0rd!")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_test_id("user-name")).to_be_visible()
    cookie = next(c for c in page.context.cookies() if c["name"] == "session")
    assert cookie["httpOnly"] is True and cookie["sameSite"] == "Lax"
    assert "session" not in page.evaluate("document.cookie")      # invisible to JavaScript


def test_access_control_on_pages_and_api(page: Page, base_url):
    """A01: a customer cannot open the admin page or call the admin API."""
    token = new_token(page)
    page.context.add_cookies([{"name": "session", "value": token, "url": base_url}])
    page.goto("/admin")
    expect(page.get_by_test_id("forbidden")).to_be_visible()
    response = page.request.post("/api/products", data={"name": "Hack", "category": "Home", "price": 1, "stock": 1})
    assert response.status == 403


def test_other_customers_order_is_not_found(page: Page, base_url):
    """A01 (IDOR): change the order number in the address: someone else's order must not be shown."""
    owner = new_token(page)
    page.request.post("/api/cart/items", data={"product_id": 1}, headers={"Authorization": f"Bearer {owner}"})
    number = page.request.post("/api/orders", headers={"Authorization": f"Bearer {owner}"}, data={
        "full_name": "Owner", "phone": "9876543210", "address": "12 MG Road", "city": "Pune", "state": "Maharashtra",
        "pin": "411001", "payment_method": "upi", "upi_id": "owner@okbank"}).json()["number"]
    page.context.add_cookies([{"name": "session", "value": new_token(page), "url": base_url}])
    page.goto(f"/orders/{number}")
    expect(page.get_by_test_id("not-found")).to_have_text("We could not find that order.")


def test_script_in_a_review_is_shown_as_text(customer_page: Page):
    """A03 Injection (stored XSS): a review containing a script is stored and shown, but never run."""
    dialogs = []
    customer_page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    customer_page.goto("/products/9")
    payload = "<img src=x onerror=alert('xss')> Great mug"
    customer_page.get_by_label("Rating").select_option("4")
    customer_page.get_by_label("Comment").fill(payload)
    customer_page.get_by_role("button", name="Submit review").click()
    expect(customer_page.get_by_test_id("review-list")).to_contain_text(payload)
    customer_page.reload()                                   # stored XSS runs when the page is shown again
    expect(customer_page.get_by_test_id("review-list")).to_contain_text(payload)
    assert dialogs == []


def test_logout_ends_the_session_on_the_server(customer_page: Page, base_url):
    """A07: after logging out, the old session cookie must stop working."""
    customer_page.goto("/products")
    old_cookie = next(c for c in customer_page.context.cookies() if c["name"] == "session")
    customer_page.get_by_role("button", name="Log out").click()
    expect(customer_page).to_have_url(f"{base_url}/login")
    customer_page.context.add_cookies([old_cookie])          # an attacker who stole the old cookie
    customer_page.goto("/cart")
    expect(customer_page).to_have_url(f"{base_url}/login?next=/cart")
