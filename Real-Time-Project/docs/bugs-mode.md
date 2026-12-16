# Bugs mode: a bug hunt

Start ShopEasy with seven deliberate bugs and find them: first by exploring and testing by hand, then by checking which automated tests catch them.

```bash
# the app alone, for manual testing
SHOPEASY_BUGS=1 python -m shopeasy_app --reset        # PowerShell: $env:SHOPEASY_BUGS="1"; python -m shopeasy_app --reset

# the whole automated suite against the buggy app
pytest --bugs-mode -n 4
```

## Rules of the hunt

1. Read [requirements.md](requirements.md) first: a bug is a difference between a requirement and the app's behaviour.
2. Time box: 60 minutes of exploratory testing, in pairs.
3. Write each bug with the template in [bug-reports.md](bug-reports.md), with the requirement ID.
4. Then run `pytest --bugs-mode -n 4` and compare: which bugs did the suite catch that you missed, and the other way round?

Hints: two bugs are about money, two about stock, one about search, one about the admin, one is visible only in the browser.

<details><summary>Answer key (instructors)</summary>

| # | Bug | Requirement | Caught by |
| --- | --- | --- | --- |
| 1 | FIRST10 discount is not capped at Rs 200 | REQ-CART-03 | `test_first10_is_10_percent_up_to_200[capped_at_200]`, `test_first10_coupon`, the end-to-end purchase |
| 2 | Cash on delivery is allowed for Rs 5,000 and more | REQ-CHK-02 | `test_cash_on_delivery_only_under_5000[5000_refused]`, `test_cash_on_delivery_refused_from_5000` |
| 3 | Search is case-sensitive ("mouse" finds nothing) | REQ-CAT-02 | `test_search_ignores_upper_and_lower_case`, `test_search_finds_matching_products` |
| 4 | Cancelling an order does not put the stock back | REQ-ORD-02 | `test_cancel_gives_the_stock_back`, `test_cancel_and_stock_comes_back` |
| 5 | Quantity can be more than the stock | REQ-CART-01 | `test_cannot_add_more_than_stock` (API and UI) |
| 6 | Admin can save a product with price 0 or less | REQ-ADMIN-01 | `test_product_validation[price-0]`, `[price--1]`, `test_admin_sees_validation_errors` |
| 7 | UI only: the cart badge does not update after removing an item | REQ-CART-02 | `test_remove_after_confirming`, `test_removing_everything_shows_the_empty_cart` |

Note how bug 7 is invisible to every API test: the server is right, the screen is wrong. That is why a suite needs both levels.

</details>
