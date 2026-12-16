# Sauce Demo store: product requirements

## REQ-01 Login
Users log in with a username and password. Wrong credentials show "Epic sadface: Username and password do not match any user in this service". An empty username shows "Epic sadface: Username is required"; an empty password shows "Epic sadface: Password is required".

## REQ-02 Locked users
The user locked_out_user cannot log in and sees "Epic sadface: Sorry, this user has been locked out."

## REQ-03 Product list
After login the Products page lists 6 products, each with a name, description, price and an Add to cart button.

## REQ-04 Sorting
Products can be sorted by Name (A to Z), Name (Z to A), Price (low to high) and Price (high to low). The default order is Name (A to Z).

## REQ-05 Cart
Add to cart changes the button to Remove and increases the cart badge by one. Remove decreases it. When the cart is empty the badge is not shown.

## REQ-06 Checkout information
Checkout requires first name, last name and postal code. Missing values show "Error: First Name is required", "Error: Last Name is required" or "Error: Postal Code is required", checked in that order.

## REQ-07 Checkout overview
The overview lists the items and shows Item total (sum of prices), Tax (8% of the item total, rounded to cents) and Total (item total plus tax).

## REQ-08 Order completion
Finish completes the order, shows "Thank you for your order!" and empties the cart. Cancel on the information page returns to the cart; Cancel on the overview returns to the Products page.

## REQ-09 Logout
Logout from the menu returns to the login page. Protected pages cannot be opened after logout; opening /inventory.html shows an error on the login page.

## Product prices
Sauce Labs Backpack $29.99; Sauce Labs Bike Light $9.99; Sauce Labs Bolt T-Shirt $15.99; Sauce Labs Fleece Jacket $49.99; Sauce Labs Onesie $7.99; Test.allTheThings() T-Shirt (Red) $15.99.

## Test users
standard_user works normally. locked_out_user is locked. problem_user and error_user have known defects and are used for bug-finding practice. All users share the password secret_sauce.
