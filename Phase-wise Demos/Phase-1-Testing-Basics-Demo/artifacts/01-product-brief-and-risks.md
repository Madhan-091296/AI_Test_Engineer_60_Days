# 01 · Product brief and risk list (Day 1)

## Product brief (course version)

Sauce Demo is a real public demo store. It has no published requirements, so the course uses this brief. Rules marked **(practice rule)** are added for test design practice and do not all exist on the real site; when the site behaves differently, that is a discussion point, not a mistake.

| ID | Requirement |
| --- | --- |
| REQ-01 | Users log in with username and password. Wrong credentials show an error. |
| REQ-02 | `locked_out_user` cannot log in and sees a locked-out message. |
| REQ-03 | **(practice rule)** After 3 wrong passwords in a row, the account locks for 15 minutes. |
| REQ-04 | The product list shows 6 products with name, description, price and image. |
| REQ-05 | Products can be sorted: Name A-Z, Name Z-A, Price low-high, Price high-low. |
| REQ-06 | Users add and remove products; the cart badge shows the number of items. |
| REQ-07 | Checkout requires first name, last name and postal code. |
| REQ-08 | **(practice rule)** Postal code: 3 to 10 characters, letters, digits and spaces only. |
| REQ-09 | The overview shows item total, tax (8%) and total. |
| REQ-10 | Finish places the order, shows "Thank you for your order!" and empties the cart. |
| REQ-11 | **(practice rule)** Members get free shipping; orders over $50 get 10% off; a coupon gives another 5% to members only. |
| REQ-12 | Logout returns to the login page; protected pages cannot be opened after logout. |

## Feature map

| Feature | Screens | Main users |
| --- | --- | --- |
| Login / logout | Login page, menu | All |
| Product list and sorting | Inventory page | Shoppers |
| Product details | Item page | Shoppers |
| Cart | Cart page, badge | Shoppers |
| Checkout | Information, overview, complete pages | Shoppers |

## Error → defect → failure (real example from `problem_user`)

| Step | Example |
| --- | --- |
| Error (human mistake) | A developer maps every product to the same image file |
| Defect (in the code) | The image path is wrong for all products |
| Failure (what users see) | Every product shows the same dog picture |

## Risk list (top 25, by impact)

| # | Feature | What could go wrong | Impact | Principle it shows |
| --- | --- | --- | --- | --- |
| 1 | Login | Valid user cannot log in | High | Test early: blocks everything |
| 2 | Login | Locked user can log in | High | Security |
| 3 | Login | Error message reveals whether the username exists | Medium | Security |
| 4 | Logout | Inventory page opens after logout via the URL | High | Security |
| 5 | Product list | Wrong price shown | High | Money |
| 6 | Product list | Wrong or missing images | Medium | Seen with problem_user |
| 7 | Sorting | Price sort is alphabetical ($15.99 before $7.99) | Medium | Classic defect |
| 8 | Sorting | Sort does nothing | Medium | Seen with problem_user |
| 9 | Cart | Badge count differs from items in cart | High | Defects cluster around the cart |
| 10 | Cart | Removed item still checked out | High | Data consistency |
| 11 | Cart | Cart lost after refresh | Medium | State |
| 12 | Checkout | Order placed with empty fields | High | Validation |
| 13 | Checkout | Tax calculated wrongly | High | Money |
| 14 | Checkout | Total does not equal item total + tax | High | Money |
| 15 | Checkout | Double-click Finish places two orders | High | Error guessing |
| 16 | Checkout | Back button after Finish re-submits | Medium | Error guessing |
| 17 | Checkout | Postal code accepts 500 characters | Low | Boundary |
| 18 | Checkout | Last name field cannot be typed into | High | Seen with problem_user |
| 19 | All | Slow pages for some users | Medium | Seen with performance_glitch_user |
| 20 | All | Layout broken on a 375 px phone screen | Medium | Compatibility |
| 21 | All | Not usable with keyboard only | Medium | Accessibility |
| 22 | All | Works on Chrome but not Safari | Medium | Context matters |
| 23 | Item page | Add to cart from item page does not update badge | Medium | Integration |
| 24 | Menu | "Reset App State" does not clear the cart | Low | Function |
| 25 | All | Session continues forever without timeout | Low | Security |

## Which STLC phase was this?

Requirement analysis (understanding the product and its rules) and the start of test planning (deciding what matters most). The risk list drives everything that follows.
