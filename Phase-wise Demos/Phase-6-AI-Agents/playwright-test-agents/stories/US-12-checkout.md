# US-12: Check out the cart

**As a** shopper, **I want to** check out the items in my cart, **so that** I can buy them.

## Acceptance criteria

1. From the cart, Checkout opens a form asking for first name, last name and postal code; all three are required.
2. Missing values show "Error: First Name is required", "Error: Last Name is required" or "Error: Postal Code is required".
3. Continue shows an overview with the items, Item total, Tax (8%) and Total.
4. Finish shows "Thank you for your order!" and the cart is empty afterwards.
5. Cancel on the overview returns to the Products page without placing the order.

## Notes for the planner

- Application: https://www.saucedemo.com (user standard_user / secret_sauce, set up by tests/seed.spec.ts).
- Cover the happy path, each required-field error, totals and cancel. Scenarios must be independent.
