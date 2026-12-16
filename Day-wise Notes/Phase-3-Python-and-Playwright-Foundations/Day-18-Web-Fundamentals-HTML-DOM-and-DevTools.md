# Day 18: Web Fundamentals: HTML, the DOM, DevTools and Selectors

AI Test Engineer Course · Phase 3: Python and Playwright Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Before you automate a web page, you must be able to read one. Today you learn how a page reaches the browser, how it is built (HTML, CSS, JavaScript, the DOM), how to look inside it with Chrome DevTools, and how to point at exactly one element with CSS selectors, XPath, and roles and accessible names. You also start **ShopEasy**, the practice shop you will test for the rest of the course.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 60 min | How the web works, running ShopEasy, HTML and the DOM, DevTools (Elements, Console, Network, Application), CSS selectors, XPath, roles and accessible names, locator strategy, AI and locators |
| Hands-on lab | 90 min | Find 20 ShopEasy elements, watch its API calls and cookies, compare your locators with AI's |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain what happens between typing a URL and seeing a page.
2. Read HTML and explain the DOM.
3. Use DevTools to inspect elements, run JavaScript, watch network requests and see cookies.
4. Write CSS selectors and XPath expressions, and name an element's role and accessible name.
5. Choose the most stable locator, and judge AI-suggested locators critically.

**Before you start.** Days 15 to 17 done. Google Chrome installed.

## At work: where today's skill is used

> 🏢 **At work.** A hospital's appointment site has 400 automated checks. After a redesign, 150 fail overnight, all with "element not found". The testers who understand the DOM and locators fix them in a morning, because they chose locators that describe what an element *is* ("the Book button") instead of where it happened to sit ("the third div in the second column"). Today is about choosing locators like that.

## 1. How the web works

> 💡 **In plain words:** your browser is a customer at a counter. It asks for a page (a **request**); the server hands back the page (a **response**); then the browser asks for every picture, style and script the page mentions, and draws the result.

```
https://shop.example.com:443/products?q=mouse&page=2#reviews
└─┬─┘   └──────┬───────┘└┬┘└───┬───┘└─────────┬────┘└──┬───┘
scheme       host      port  path          query      fragment
```

1. You type a URL; the browser sends an HTTP **request** (`GET /products?q=mouse`).
2. The server answers with a **status code** (200 OK, 404 Not Found...) and a **body**: the HTML.
3. The browser reads the HTML and requests the CSS (looks), JavaScript (behaviour) and images it mentions.
4. JavaScript can ask the server for more data later, without reloading the page (an API call returning JSON). ShopEasy's product list arrives exactly like that.
5. The server remembers who you are with a **cookie**: a small note the browser sends back with every request.

| Part | Job | A tester cares because... |
| --- | --- | --- |
| HTML | What is on the page (structure) | Locators point at HTML elements |
| CSS | How it looks | Hidden or covered elements cannot be clicked |
| JavaScript | What it does (behaviour) | Content appears late; tests must wait for it |
| API calls | Data from the server | You can test and mock them (Days 29, 33-36) |

## 2. Start ShopEasy, your practice shop

ShopEasy is a complete online shop that runs on your own computer: products, cart, coupons, checkout, orders and an admin area, with a database and a REST API. It never goes down, and you can reset its data at any time. It is part of the [real-time project](../../Real-Time-Project/README.md).

```bash
cd Real-Time-Project/shopeasy-app
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m shopeasy_app --reset          # leave this terminal open
```

Open http://127.0.0.1:8000. Log in as `asha@shopeasy.test` with password `Passw0rd!`. Keep it running for today's lab. The rules the shop follows are in [requirements.md](../../Real-Time-Project/docs/requirements.md).

## 3. HTML and the DOM

> 💡 **In plain words:** a web page is like a building. **HTML** is the list of rooms and furniture (a heading here, a button there); the **DOM** is the live floor plan the browser keeps in memory, which can change while you are looking at it.

ShopEasy's login form:

```html
<form method="post" action="/login">
  <label for="email">Email</label>
  <input id="email" name="email" type="email" autocomplete="username" required>
  <label for="password">Password</label>
  <input id="password" name="password" type="password" required>
  <button type="submit" class="primary">Log in</button>
</form>
```

- **Tags** say what an element is: `form`, `label`, `input`, `button`, `a` (link), `h1`-`h6` (headings), `ul`/`li` (lists), `table`, `select` (dropdown), `iframe` (a page inside the page).
- **Attributes** add details: `id` (meant to be unique), `name`, `class` (for styling; often shared), `type`, `href`, and custom ones such as `data-testid` that developers add for tests.
- **Text** sits between opening and closing tags: `<button>Log in</button>`.
- `<label for="email">` connects the label to the input with `id="email"`. Screen readers, and Playwright's `get_by_label("Email")`, use that link.

The **DOM (Document Object Model)** is the browser's live tree of these elements. JavaScript changes it while you watch: on ShopEasy's products page, the product cards are added by JavaScript after the product API answers. The HTML file the server sent does not contain them; the DOM does. That is why tests must wait (Day 21).

## 4. Chrome DevTools: a tester's microscope

Open it with F12 (or right-click an element > **Inspect**).

| Tab | Use it to... |
| --- | --- |
| **Elements** | See the live DOM; hover to highlight; edit text or attributes to try something; Ctrl+F to test a selector or XPath ("1 of 1" means unique) |
| **Console** | Run JavaScript: `document.querySelectorAll(".product-card").length`, `$x("//h1")`; see JavaScript errors in red |
| **Network** | Every request the page makes: method, URL, status, time, response. Filter by **Fetch/XHR** for API calls |
| **Application** | Cookies (ShopEasy's `session` cookie), local storage, session storage |
| Device toolbar (Ctrl+Shift+M) | See the page at phone and tablet sizes |
| Accessibility pane (in Elements) | An element's role and accessible name |

Tip: in Network, right-click a request > **Copy** > **Copy as cURL** gives you the exact request to replay or to paste into Postman (Day 33).

## 5. CSS selectors

> 💡 **In plain words:** a locator is a postal address for one element on the page. `#email` is like "house number email"; good addresses are short, unique and do not change when the page is redecorated.

| Selector | Matches | ShopEasy example |
| --- | --- | --- |
| `#id` | The element with that id | `#email` |
| `.class` | Elements with that class | `.product-card` |
| `tag` | All elements of a tag | `h1` |
| `[attr='value']` | Attribute equals | `[data-testid='cart-badge']` |
| `[attr*='part']` | Attribute contains | `[id*='card']` (card_number, card_expiry, card_cvv) |
| `[attr^='start']` | Attribute starts with | `[name^='card_']` |
| `tag[attr]` | Tag that has an attribute | `input[required]` |
| `parent child` | A descendant | `.product-card .price` |
| `parent > child` | A direct child | `#product-list > li` |
| `tag.class` | Tag with a class | `button.primary` |
| `a, b` | Either | `#email, #password` |
| `:nth-child(n)` | The nth child | `#product-list > li:nth-child(2)` |

CSS cannot select by visible text. Playwright's text and role locators can (Day 20).

## 6. XPath

> 💡 **In plain words:** XPath is giving directions through the building: "in the form, find the input after the Email label". It is powerful, but long directions break easily when furniture moves, so prefer short, stable addresses.

| XPath | Matches |
| --- | --- |
| `//input[@id='email']` | The input with id `email` |
| `//button[text()='Log in']` | A button whose text is exactly "Log in" |
| `//h2[contains(text(),'Mouse')]` | A heading whose text contains "Mouse" |
| `//li[@data-testid='product-card'][.//h2[text()='Wireless Mouse']]//button` | The Add to cart button in the Wireless Mouse card |
| `//h2[text()='Wireless Mouse']/ancestor::li//button` | The same, moving up from the name to the card |
| `(//li[@data-testid='product-card'])[1]` | The first product card |
| `//label[text()='Email']/following-sibling::input[1]` | The input right after the Email label |

- `//` searches anywhere below; `/` means a direct child; `..` is the parent.
- **Absolute XPath** (`/html/body/main/div[2]/ul/li[3]/button`) breaks on any layout change. Never use it.

## 7. Roles and accessible names

> 💡 **In plain words:** a role is what an element *is* to a person (a button, a link, a text box, a heading); the accessible name is what it is *called* (the "Log in" button). Screen readers announce exactly these two things, and Playwright can find elements the same way.

| HTML | Role | Accessible name |
| --- | --- | --- |
| `<button>Log in</button>` | button | Log in |
| `<a href="/cart">Cart</a>` | link | Cart |
| `<label for="email">Email</label><input id="email">` | textbox | Email |
| `<input type="search" placeholder="Search by name">` with label "Search products" | searchbox | Search products |
| `<select id="sort">` with label "Sort by" | combobox | Sort by |
| `<input type="radio">` inside `<label>Express...</label>` | radio | Express... |
| `<h1>Products</h1>` | heading (level 1) | Products |
| `<li>` | listitem | its text |
| `<button aria-label="Remove Wireless Mouse">Remove</button>` | button | Remove Wireless Mouse (aria-label wins) |

See them in DevTools: select an element and open the **Accessibility** pane. Finding elements by role and name has two benefits: the locator survives layout and class changes, and if it does not work, the page is probably hard to use with a screen reader too (Day 39).

## 8. Locator strategy: which locator to choose

![Locator preference ladder](../images/d18-locator-ladder.svg)

In order of preference:

1. **Role and name:** `get_by_role("button", name="Log in")`. Survives redesigns; also checks the element is usable.
2. **Label or placeholder** for form fields: `get_by_label("Email")`.
3. **Visible text** for content: `get_by_text("Your cart is empty.")`.
4. **Test id:** `get_by_test_id("cart-badge")` for `data-testid` attributes added for testing.
5. **CSS** with stable attributes or classes: `#email`, `.product-card`.
6. **XPath**, only when nothing else works.
7. **Never:** absolute XPath, auto-generated ids or classes (`input-7f3a9`, `css-1x2y3z`), long chains of positions.

A good locator is **unique** (one match), **stable** (survives layout changes) and **readable**. Day 20 shows every Playwright locator in depth.

## 9. AI and locators

AI can suggest locators if you paste HTML. Its usual mistakes: attributes that do not exist (it cannot see the live page), long brittle XPaths, positions instead of meaning, and not knowing an id is auto-generated.

```
Here is the HTML of a product card from our shop. Suggest the most stable locator for the
"Add to cart" button of the product named "Wireless Mouse". Prefer a role with a name, scoped to
the card; then a data-testid; then CSS. No absolute XPath. Explain why each is stable.
<html> ... </html>
```

Always test AI's locator in DevTools (Ctrl+F shows "1 of 1").

## 10. Hands-on lab (90 min)

ShopEasy must be running (section 2).

### Part A: Find 20 elements (40 min)

For each element, write the best CSS selector and, where useful, an XPath; check each with Ctrl+F in the Elements tab ("1 of 1" or the expected count); and write down its role and accessible name from the Accessibility pane.

| # | Page | Element |
| --- | --- | --- |
| 1 | /login | Email box |
| 2 | /login | Password box |
| 3 | /login | Log in button |
| 4 | /login (after a wrong password) | Error message |
| 5 | /products | Search box |
| 6 | /products | Category dropdown |
| 7 | /products | Sort dropdown |
| 8 | /products | All product cards (one locator, 8 matches) |
| 9 | /products | The price of "Clean Code" |
| 10 | /products | Add to cart button of "Wireless Mouse" |
| 11 | /products | The "Next" page button |
| 12 | header | Cart link and badge |
| 13 | header | "Log out" button |
| 14 | /products/1 | Quantity box |
| 15 | /cart | Coupon code box |
| 16 | /cart | Express delivery option |
| 17 | /cart | Order total |
| 18 | /checkout | PIN code box and its error message |
| 19 | /help | The help assistant frame |
| 20 | footer | "Terms and conditions" link |

<details><summary>Sample answers for some elements</summary>

1 `#email` (textbox "Email") · 3 `button[type='submit']` or `//button[text()='Log in']` (button "Log in") · 4 `[data-testid='login-error']` · 5 `#q` (searchbox "Search products") · 8 `[data-testid='product-card']` (8 listitems) · 9 `//li[.//h2[text()='Clean Code']]//*[@data-testid='product-price']` · 10 `//h2[text()='Wireless Mouse']/ancestor::li//button` · 12 `[data-testid='cart-link']`, `[data-testid='cart-badge']` · 15 `#coupon` (textbox "Coupon code") · 17 `[data-testid='summary-total']` · 18 `#pin`, `[data-testid='error-pin']` · 19 `iframe[title='Help assistant']` · 20 `a[href='/terms']` (link "Terms and conditions")

</details>

### Part B: Watch the network and the cookie (20 min)

1. Open /products with DevTools > Network > Fetch/XHR, and reload. Click the `products?...` request: what is the method, the status, the response time? Open **Response**: how many items, and what fields does each have?
2. Search for "mouse". Which new request appears, and what is in its query string?
3. Add a product to the cart. Which request is sent (method and URL)? What does its response contain?
4. Application > Cookies: find the `session` cookie. Delete it and reload /cart: what happens, and why?

### Part C: Compare with AI (20 min)

Copy the HTML of one product card (right-click the `<li>` > Copy > Copy outerHTML) and ask AI for locators for elements 9 and 10 with the section 9 prompt. Test each one.

| # | My locator | AI locator | AI's works? (match count) | Which is more stable, and why |
| --- | --- | --- | --- | --- |

### Part D: Change the page (10 min)

In the Elements tab, double-click the text of the "Log in" button and change it to "Sign in". Which of your locators for element 3 still work? This is what a copy change does to a test suite.

## 11. Assignment (due before Day 19)

1. Finish all 20 locators with CSS, XPath (where useful), role and name.
2. Write a half page: the three locators from your list most likely to break in a redesign, and why.
3. In Network, find which request ShopEasy sends when you apply the coupon FIRST10 in the cart, and what its response contains.

## 12. Quiz

<details><summary>1. What is the DOM, and why can it differ from the HTML the server sent?</summary>

The browser's live tree of the page's elements. JavaScript changes it after the page loads, for example adding ShopEasy's product cards after the API answers.

</details>

<details><summary>2. Name the parts of `https://shop.example.com/products?q=mouse`.</summary>

Scheme `https`, host `shop.example.com`, path `/products`, query `q=mouse`.

</details>

<details><summary>3. Write a CSS selector for an element with `data-testid="cart-badge"`.</summary>

`[data-testid='cart-badge']`

</details>

<details><summary>4. Write an XPath for a button whose text is "Log in".</summary>

`//button[text()='Log in']`

</details>

<details><summary>5. Why avoid absolute XPath?</summary>

Any change to the page layout breaks it; it is long, unreadable and brittle.

</details>

<details><summary>6. What are the role and accessible name of `<button aria-label="Remove Wireless Mouse">Remove</button>`?</summary>

Role `button`, name "Remove Wireless Mouse" (the `aria-label` wins over the text).

</details>

<details><summary>7. Which DevTools tab shows the API calls a page makes, and which shows its cookies?</summary>

Network (filter Fetch/XHR) and Application.

</details>

<details><summary>8. How do you check a locator matches exactly one element?</summary>

In the Elements tab press Ctrl+F, type the CSS selector or XPath, and check it says "1 of 1".

</details>

## 13. Interview questions with model answers

<details><summary>1. What locator strategy do you follow?</summary>

User-facing locators first: role and accessible name, then labels for form fields, visible text, and test ids; CSS with stable attributes next; XPath only when nothing else works; never absolute XPath or generated ids. Each locator must be unique, stable and readable, and lives in a page object so it is fixed in one place.

</details>

<details><summary>2. CSS selector or XPath: which is better?</summary>

CSS is shorter, more readable and enough for most cases. XPath can match by text and move up the tree (ancestor, parent). In Playwright, role and text locators cover most of XPath's advantages, so XPath is rarely needed.

</details>

<details><summary>3. How do you handle dynamic ids like "button-7f3a9"?</summary>

Do not use them. Use the role and name, a label, nearby stable text, an attribute prefix (`[id^='button-']`) if the stable part is meaningful, or ask developers for a `data-testid`.

</details>

<details><summary>4. What does a tester use the Network tab for?</summary>

To see the API calls behind a page: method, URL, status, timing, request and response bodies. It shows whether a bug is in the page or in the data it got, finds undocumented APIs to test, and gives requests to replay in Postman or tests.

</details>

## 14. Recap

1. A page is a response to a request; JavaScript then changes the DOM and calls APIs.
2. HTML elements have tags, attributes and text; labels connect to inputs.
3. DevTools: Elements to inspect, Console for JavaScript, Network for API calls, Application for cookies.
4. CSS and XPath point at elements; roles and accessible names describe them the way users do.
5. Prefer role, label, text and test ids; never absolute XPath; always check a locator is unique.
