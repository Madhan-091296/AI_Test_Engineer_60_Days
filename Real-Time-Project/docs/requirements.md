# ShopEasy requirements (user stories and acceptance criteria)

This is the product backlog the ShopEasy team agreed with the business. Every rule has an ID (for example **REQ-CART-03**). Test cases, automated tests and bug reports refer to these IDs, so anyone can trace a rule to its tests ([traceability.md](traceability.md)).

Prices are in Indian rupees and include GST. The customer policies are the same as in the ShopEasy support bot of Phase 7.

## Accounts

**REQ-AUTH-01 Register.** As a visitor, I want to create an account so that I can shop.
- Name: 2 to 60 characters. Email: a valid address, not already registered (message "An account with this email already exists.").
- Password: at least 8 characters with a letter, a number and a symbol.
- Password and confirmation must match ("Passwords do not match.").
- After registering, the visitor is sent to the login page with "Account created. Please log in."

**REQ-AUTH-02 Log in.** As a customer, I want to log in with my email and password.
- Wrong email or wrong password show the same message: "Email or password is incorrect." (never say which one was wrong).
- After a failed login, the email stays filled in and the password is cleared.
- A visitor who opens a page that needs login (cart, checkout, orders, profile) is sent to the login page, and back to that page after logging in.

**REQ-AUTH-03 Lockout.** After 5 wrong passwords in a row, the account is locked: "Your account is locked. Contact support." A successful login resets the count.

**REQ-AUTH-04 Log out.** Logging out ends the session on the server: the old session can no longer be used, in the browser or in the API.

## Catalogue

**REQ-CAT-01 List and pages.** Products are shown 8 per page with "Page X of Y", Previous and Next.

**REQ-CAT-02 Search.** Search finds products whose name contains the text, ignoring upper and lower case. No match shows "No products match your search." The search is kept in the address, so reloading or sharing the link shows the same results.

**REQ-CAT-03 Filter.** Filter by category: Electronics, Books, Home, Clothing.

**REQ-CAT-04 Sort.** Sort by name (A to Z, Z to A) and price (low to high, high to low).

**REQ-CAT-05 Stock.** Out-of-stock products show "Out of stock" and the Add to cart button is disabled. Products with 5 or fewer left show "Only N left".

**REQ-CAT-06 Loading and errors.** While products load, "Loading products..." is shown. If loading fails, "We could not load products." is shown with a Try again button.

**REQ-CAT-07 Details.** A product page shows name, price, category, description, stock and, for Final Sale products, "Final Sale: no returns".

**REQ-REV-01 Reviews.** Logged-in customers can review a product once: rating 1 to 5 and a comment of 3 to 500 characters. The page shows the average rating and the reviews.

## Cart

**REQ-CART-01 Add.** Adding a product that is already in the cart adds to its quantity. Quantity per product: 1 to 10, and never more than the stock ("Only N left in stock."). The cart badge in the header shows the number of items.

**REQ-CART-02 Change and remove.** Customers can change quantities and remove items. Removing asks for confirmation ("Remove X from your cart?"). An empty cart shows "Your cart is empty."

**REQ-CART-03 Coupon FIRST10.** 10% off the subtotal, at most Rs 200, only for a customer's first order (cancelled orders do not count). The code is not case-sensitive. Unknown codes: "This coupon code does not exist."

**REQ-CART-04 Delivery.** Standard delivery is free (3 to 5 business days). Express costs Rs 149 (1 to 2 business days). Total = subtotal - discount + delivery.

## Checkout

**REQ-CHK-01 Address.** Full name (letters), 10-digit mobile number starting with 6, 7, 8 or 9, address (5 to 200 characters), city, state (from the list), 6-digit PIN code not starting with 0. Each error is shown next to its field.

**REQ-CHK-02 Payment.** UPI (an ID like name@bank), card (16 digits passing the Luhn check, expiry MM/YY not in the past, 3-digit CVV), net banking (choose a bank), cash on delivery (only when the total is under Rs 5,000). Only the fields of the chosen method are shown.

**REQ-CHK-03 Place order.** The order gets a number like SE-10001 and status Placed; stock goes down; the cart is emptied; the customer sees "Thank you! Your order SE-10001 is placed." While the order is being placed, the button is disabled so it cannot be placed twice.

## Orders

**REQ-ORD-01 History.** Customers see their orders (newest first) and each order's details, and can download them as a CSV file.

**REQ-ORD-02 Cancel.** Only Placed orders can be cancelled (after confirming). Cancelling puts the stock back.

**REQ-ORD-03 Return.** Delivered orders can be returned within 14 days of delivery (day 14 included), except orders containing Final Sale items.

**REQ-ORD-04 Privacy.** Customers can see only their own orders. Someone else's order number shows "Not found", never the order.

## Administration

**REQ-ADMIN-01 Products.** Admins can add, edit and delete products. Price must be greater than 0; stock is a whole number, 0 or more. Customers cannot open the admin page ("You do not have permission to open this page.") or call the admin API (403).

**REQ-ADMIN-02 Order status.** Admins move orders Placed → Shipped → Delivered, one step at a time.

## Profile and help

**REQ-PROF-01 Photo.** Customers can upload a PNG or JPG profile photo up to 1 MB.

**REQ-HELP-01 Help.** The help centre has a help assistant (in an embedded frame) and FAQs. Terms and conditions open in a new tab.

## Non-functional requirements

**REQ-NFR-01 Accessibility.** Pages meet WCAG 2.2 level AA; everything works with the keyboard.

**REQ-NFR-02 Security.** Text entered by users or admins is never run as code (no XSS). Every API change needs a valid session; admin actions need the admin role. Responses carry basic security headers.

**REQ-NFR-03 Responsive.** On phones, the menu folds into a Menu button and products are shown in one column.

**REQ-NFR-04 API.** Every error response has the same shape: `{"error": {"code", "message", "field"}}`. The API is documented at `/docs` (OpenAPI).
