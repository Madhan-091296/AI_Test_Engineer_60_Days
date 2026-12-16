# Phase 3 Test (Days 15 to 24)

AI Test Engineer Course · Phase 3: Python and Playwright Foundations · used after [Day 24](Day-24-Page-Object-Model-and-Framework-Design.md)

**20 questions, 30 minutes, 1 mark each.** Write your answers first, then open the answer key. Pass mark: 14 of 20.

## Questions

**Python (Days 15 to 17)**

1. What does `"Rs 1,299.00".replace("Rs", "").replace(",", "").strip()` return, and what is its type?
2. Write a list comprehension that turns `["Rs 299.00", "Rs 1,299.00"]` into `[299.0, 1299.0]`.
3. `expected = {"A", "B", "C"}` and `actual = {"B", "C", "D"}`. What do `expected - actual` and `actual - expected` give?
4. What is the difference between `product["rating"]` and `product.get("rating")` when the key is missing?
5. Why should a test-data reader build paths from `Path(__file__)` instead of the current folder?
6. Why is a bare `except:` dangerous?

**Web and locators (Days 18 and 20)**

7. Which DevTools tab shows the API calls a page makes?
8. Put these in the course's order of preference: CSS selector, `get_by_role`, absolute XPath, `get_by_test_id`, `get_by_label`.
9. `get_by_role("link", name="Log")` matches the "Log in" link. Why, and how do you match only a link called exactly "Log"?
10. `get_by_label("UPI")` matches two elements at checkout. What is the error called, and give one fix.
11. How do you find the Add to cart button inside the "Desk Lamp" product card only?

**Waiting (Days 19 and 21)**

12. Why does `page.get_by_test_id("product-card").count()` sometimes return 0 right after `goto`, and what do you do instead?
13. Name three actionability checks Playwright runs before a click.
14. When do you use `assert` instead of `expect`?
15. Why is `wait_for_load_state("networkidle")` a poor way to wait?

**Tricky elements (Day 22)**

16. How do you accept a JavaScript confirm dialog that a click opens?
17. How do you type into a field inside an iframe?

**Pytest and POM (Days 23 and 24)**

18. What does code after `yield` in a fixture do?
19. How do you run every test in Chromium and WebKit with pytest-playwright?
20. Why should page objects not contain assertions about business results?

<details><summary>Answer key (open after you finish)</summary>

1. `"1299.00"`, a `str`. You still need `float(...)` to get the number 1299.0.
2. `[float(t.replace("Rs", "").replace(",", "")) for t in prices]`.
3. `{"A"}` (missing) and `{"D"}` (unexpected).
4. Square brackets raise `KeyError`; `.get()` returns `None` (or a default you give).
5. So the script finds its files whichever folder it is run from (a terminal, VS Code, CI).
6. It catches every error, including real bugs and typos, and hides them.
7. Network (filter by Fetch/XHR).
8. `get_by_role`, `get_by_label`, `get_by_test_id`, CSS selector, absolute XPath (never).
9. Names match as a case-insensitive substring by default. Use `exact=True`.
10. A strict mode violation. Fixes: `get_by_role("radio", name="UPI")`, or `get_by_label("UPI", exact=True)`.
11. `cards.filter(has=page.get_by_role("heading", name="Desk Lamp", exact=True)).get_by_role("button", name="Add to cart")`.
12. `count()` reads the page immediately, and ShopEasy draws the cards after its API answers. Wait first with `expect(cards).to_have_count(8)` (or another `expect`).
13. Any three of: attached, visible, stable, receives events (not covered), enabled.
14. For plain Python values you have already collected (a sorted list, a parsed total). Anything on the page uses `expect`.
15. Pages that poll or stream never become idle, so the wait is slow or times out. Wait for the element or response you need.
16. Register a handler before the click: `page.once("dialog", lambda d: d.accept())`.
17. `page.frame_locator("iframe[title='Help assistant']").get_by_label("Your question").fill("...")`.
18. Tear-down: it runs after the test, even when the test failed.
19. `pytest --browser chromium --browser webkit`.
20. Tests decide what is correct; pages stay reusable for positive and negative tests, and the retrying `expect` stays in the test.

</details>

## Practical (optional, 45 minutes)

Without looking at the course code, write a page object `OrdersPage` for ShopEasy's `/orders` page with a locator for the order rows and a method `open_order(number)`, and one test that places an order through the UI and checks it appears on `/orders`. Compare with the [real-time project's framework](../../Real-Time-Project/shopeasy-playwright-framework/framework/pages/orders_page.py).
