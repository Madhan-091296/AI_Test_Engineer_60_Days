# Day 33: API Fundamentals and Postman

AI Test Engineer Course · Phase 5: API, Visual, Mobile, Accessibility and Performance Testing with Playwright

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Most of an application's logic sits behind APIs, and API tests are faster and more stable than UI tests. Today you learn how REST APIs work (methods, status codes, headers, authentication, JSON), find the API calls behind a page in DevTools, and explore and test ShopEasy's API by hand in **Postman**, the tool almost every team uses to try, share and document APIs. Tomorrow you send the same requests from code with Playwright.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 55 min | Client-server, REST, HTTP methods, status codes, headers, auth, JSON, what to test in an API, the Network tab, Postman (collections, environments, variables, tests, runner, Newman) |
| Hands-on lab | 95 min | Import ShopEasy's API into Postman, run the course collection, build your own requests with tests, negative tests, Newman |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain what an API is and how REST works.
2. Use GET, POST, PUT, PATCH and DELETE correctly, and read status codes and headers.
3. Explain common authentication methods.
4. Find the API calls behind a page in DevTools.
5. Build a Postman collection with environment variables and test scripts, and run it with Newman.

**Before you start.** Day 32 done. Install Postman (https://www.postman.com/downloads) and create a free account. Node.js 18+ for Newman. ShopEasy running at http://127.0.0.1:8000.

## At work: where today's skill is used

> 🏢 **At work.** A telecom company's mobile app, website and partner integrations all talk to the same backend through APIs. A bug there breaks all of them at once. API tests run many times faster than UI tests and find bugs before a screen even exists. Testers explore each new endpoint in Postman and share the collection with developers; the automated API tests that run on every build are written in code (Days 34 to 36).

## 1. What an API is

![API request flow](../images/d28-api-flow.svg)

> 💡 **In plain words:** an API is a restaurant waiter. The app (the customer) does not go into the kitchen (the server); it gives an order in a fixed format, and the waiter brings back the food, or says the kitchen is out of it (an error code).

An **API (Application Programming Interface)** lets one program talk to another. When you click "Place order", the web page sends a request to the server's API, and the server sends a response.

```
Client (browser, mobile app, test)  --request-->  Server (API)  --> database
                                    <--response--
```

**REST** is the most common style: resources (bookings, users, orders) have URLs, and HTTP methods say what to do with them. Other styles you may meet: **GraphQL** (one endpoint, client asks for exact fields) and **SOAP** (older, XML-based).

## 2. Anatomy of a request and response

```
POST https://restful-booker.herokuapp.com/booking        ← method + URL (endpoint)
Content-Type: application/json                            ← headers
Accept: application/json

{                                                         ← body (JSON)
  "firstname": "Asha",
  "lastname": "Rao",
  "totalprice": 1500,
  "depositpaid": true,
  "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-12"},
  "additionalneeds": "Breakfast"
}
```

```
HTTP/1.1 200 OK                                           ← status code
Content-Type: application/json; charset=utf-8             ← response headers

{"bookingid": 1234, "booking": { ... }}                   ← response body
```

URL parts: `https://api.example.com/v1/users/42?include=orders&page=2`
- Base URL: `https://api.example.com`
- Path: `/v1/users/42` (42 is a **path parameter**)
- Query parameters: `include=orders`, `page=2`

## 3. HTTP methods

![HTTP methods](../images/d28-http-methods.svg)

> 💡 **In plain words:** methods are the verbs of an order: **GET** = "show me the menu", **POST** = "place a new order", **PUT/PATCH** = "change my order", **DELETE** = "cancel my order".

| Method | Purpose | Example | Body? |
| --- | --- | --- | --- |
| GET | Read | `GET /booking/1` | No |
| POST | Create | `POST /booking` | Yes |
| PUT | Replace the whole resource | `PUT /booking/1` | Yes (all fields) |
| PATCH | Update some fields | `PATCH /booking/1` | Yes (changed fields) |
| DELETE | Delete | `DELETE /booking/1` | Usually no |

**Idempotent** means calling it many times has the same effect as once: GET, PUT and DELETE are idempotent; POST is not (two POSTs create two bookings).

## 4. Status codes

![Status codes](../images/d28-status-codes.svg)

> 💡 **In plain words:** status codes are the waiter's short answers: **2xx** "here you go", **4xx** "you ordered wrong" (404: no such dish, 401: who are you?), **5xx** "the kitchen had a problem".

| Range | Meaning | Common codes |
| --- | --- | --- |
| 2xx | Success | 200 OK, 201 Created, 204 No Content |
| 3xx | Redirect | 301 Moved Permanently, 304 Not Modified |
| 4xx | Client error (the request is wrong) | 400 Bad Request, 401 Unauthorized (not logged in), 403 Forbidden (logged in, not allowed), 404 Not Found, 405 Method Not Allowed, 409 Conflict, 422 Unprocessable Entity, 429 Too Many Requests |
| 5xx | Server error (the server failed) | 500 Internal Server Error, 502 Bad Gateway, 503 Service Unavailable, 504 Gateway Timeout |

A 500 in response to bad input is always a bug: the server should return a 4xx with a clear message.

## 5. Headers and authentication

> 💡 **In plain words:** headers are the notes on the envelope (language, format, who you are). An **auth token** is a wristband at an event: you show it with each request instead of logging in every time.

Common headers: `Content-Type` (format of the body you send), `Accept` (format you want back), `Authorization` (credentials), `Cookie`.

| Auth method | How it works |
| --- | --- |
| API key | A key in a header or query parameter: `x-api-key: abc123` |
| Basic auth | `Authorization: Basic <base64 of username:password>` |
| Bearer token | `Authorization: Bearer <token>`, usually a JWT from a login call |
| OAuth 2.0 | A token issued by an authorisation server after the user consents ("Login with Google") |
| Cookie / session | The server sets a cookie after login; the client sends it back |

Restful Booker uses a token from `POST /auth`, sent as a cookie: `Cookie: token=<token>`.

## 6. What to test in an API

| Area | Checks |
| --- | --- |
| Status code | Correct code for success and for every error |
| Body | Correct values, data types, required fields present |
| Schema | Structure matches the contract (Day 35) |
| Headers | Content-Type, caching, security headers |
| Negative | Missing fields, wrong types, invalid values, extra fields |
| Auth | No token → 401; wrong user → 403; expired token |
| Business rules | Checkout date after check-in; price not negative |
| Performance | Response time within limit (for example under 500 ms) |
| Idempotency | Repeating PUT or DELETE behaves correctly |
| CRUD flow | Create → read → update → read → delete → read gives 404 |

## 7. See the API calls behind a page

Every modern page is built from API calls. Open http://127.0.0.1:8000/products (ShopEasy), press F12 and open the **Network** tab, then reload:

1. Filter by **Fetch/XHR**: only data calls are shown.
2. Click `products?q=...`: **Headers** shows the method, URL and status; **Response** shows the JSON the page turned into product cards.
3. Right-click a call > **Copy** > **Copy as cURL** gives the exact request, to replay or to paste into an AI chat with "write a Playwright API test for this".

This is how testers find the APIs to test when no documentation exists, and how they check whether a bug is in the page or in the data it received.

## 8. Postman: explore and share APIs by hand

> 💡 **In plain words:** Postman is a remote control for APIs with buttons you can save: build a request once, press send, look at the answer, and keep it in a folder your whole team can open.

**Postman** is a desktop and web app for sending API requests without writing code. Almost every team uses it to try a new endpoint, reproduce a bug, share requests with developers, and document an API. Job adverts for testers ask for it more than for any other API tool.

### The parts you use every day

| Part | What it is | Example |
| --- | --- | --- |
| Request | Method, URL, headers, body, auth | `POST {{baseUrl}}/booking` with a JSON body |
| Collection | A folder of saved requests, in order | "Restful Booker" with 9 requests |
| Environment | A set of variables you can switch | `baseUrl` = test or staging address |
| Variables | `{{name}}` placeholders in URLs, headers and bodies | `{{baseUrl}}/booking/{{bookingId}}` |
| Tests (Scripts > Post-response) | JavaScript checks that run after each response | status is 200, first name is "Asha" |
| Collection Runner | Runs every request in a collection in order, optionally once per row of a CSV file | 5 bookings from `bookings.csv` |
| Newman | Runs a collection from the command line, for CI | `npx newman run collection.json -e env.json` |

### Tests and passing values between requests

```javascript
pm.test("Status is 200", () => pm.response.to.have.status(200));

pm.test("Booking has the right first name", () => {
    const body = pm.response.json();
    pm.expect(body.booking.firstname).to.eql("Asha");
});

pm.test("Response time under 2000 ms", () => {
    pm.expect(pm.response.responseTime).to.be.below(2000);
});

// save a value for the next request: later requests use {{bookingId}}
pm.environment.set("bookingId", pm.response.json().bookingid);
```

### Handy features

- **Import a cURL command** (Import > Raw text): paste what you copied from DevTools' Network tab (section 7) and Postman builds the request.
- **Code** (the `</>` button): shows the request as code in many languages, a quick start for automation.
- **Import an OpenAPI file:** Postman creates a request for every endpoint (Day 35).
- **Postbot**, Postman's AI assistant, suggests test scripts from a response. Review them like any AI code (Day 25).
- **Share** a collection with developers so they can reproduce a bug with one click. Never save real passwords or tokens in a shared collection: keep them in environment variables marked secret.

### Newman: run a collection from the command line

```bash
npx newman run restful-booker.postman_collection.json -e restful-booker.postman_environment.json
npx newman run collection.json -e env.json --iteration-data bookings.csv     # data-driven
npx newman run collection.json -e env.json --reporters cli,junit             # a report for CI
```

### Postman or Playwright? Use both

| Task | Best tool | Why |
| --- | --- | --- |
| Try a new endpoint, read its responses | Postman | Fast, visual, no code |
| Reproduce a bug and send it to a developer | Postman | Share one request or a collection |
| Document an API for the team | Postman | Collections with examples and descriptions |
| A regression suite that runs on every build | Playwright + Pytest | Code review, fixtures with cleanup, schema checks, same report as the UI tests |
| Create test data for UI tests | Playwright | One line inside the UI test (Day 36) |
| Check the API calls a page makes | Playwright | Only a browser test can see them |

A common flow: explore in Postman, then automate the checks that matter in Playwright. On Day 35 you can even give AI an exported collection and ask for Playwright tests.

## 9. Hands-on lab: ShopEasy's API in Postman (95 min)

ShopEasy's API is documented at http://127.0.0.1:8000/docs (Swagger UI): every endpoint, what to send and what comes back. Open it and try `GET /api/products` with "Try it out".

### Step 1: Import the API from its OpenAPI file (10 min)

In Postman: **Import** > Link > `http://127.0.0.1:8000/openapi.json`. Postman creates a request for every endpoint. Send `GET /api/health` and `GET /api/products/1`.

### Step 2: Run the course collection (15 min)

Import [Real-Time-Project/postman/shopeasy.postman_collection.json](../../Real-Time-Project/postman/shopeasy.postman_collection.json) and [shopeasy-local.postman_environment.json](../../Real-Time-Project/postman/shopeasy-local.postman_environment.json); select the environment. Read the requests in order:

| # | Request | Look at |
| --- | --- | --- |
| 01 | Health check | A simple test script |
| 02 | Register a new customer | The **pre-request** script that makes a new email every run, so the collection can run again and again |
| 03 | Log in | `pm.environment.set("token", ...)`: later requests send `Authorization: Bearer {{token}}` |
| 04 | Search products | Query parameters, a response-time test, saving `productId` |
| 05-06 | Add to cart, apply FIRST10 | A business rule checked in a test: total = subtotal - discount + delivery |
| 07 | Unknown coupon | A negative test: 404 and the error code |
| 08-10 | Place, get and cancel an order | Passing `orderNumber` along |
| 11 | Cancel again | 409 Conflict: the second cancel must fail |
| 12 | Cart without a token | 401 |

Run it with the **Collection Runner**. Expected: 12 requests, 26 assertions, 0 failed.

### Step 3: Your own requests (40 min)

In a new collection "My ShopEasy tests", build and test:

1. `GET /api/products?category=Books&sort=price_desc`: 3 products, all Books, prices high to low.
2. `POST /api/auth/login` with a wrong password: 401, code `invalid_credentials`. Then 5 wrong passwords for a new account, then the right one: 423 (locked).
3. `POST /api/cart/items` with quantity 11: 422. With the out-of-stock product (id 4): 409.
4. `POST /api/orders` with PIN code `060001`: 422, `field` is `pin`.
5. `PUT /api/cart/delivery` with `{"delivery": "express"}`: the total grows by 149.
6. As a customer, `POST /api/products`: 403. Log in as `admin@shopeasy.test` (password `Admin@123`) and create a product: 201.

### Step 4: Newman (15 min)

Export your collection and environment, then run both from the command line:

```bash
cd Real-Time-Project/postman
npx newman run shopeasy.postman_collection.json -e shopeasy-local.postman_environment.json
npx newman run "My ShopEasy tests.postman_collection.json" -e shopeasy-local.postman_environment.json
```

### Step 5: Extra practice (15 min)

The [Phase 5 demo](../../Phase-wise%20Demos/Phase-5-Playwright-API-Visual-A11y/README.md) has a Postman collection for the public Restful Booker API (https://restful-booker.herokuapp.com): run it and compare how that API reports errors with ShopEasy's.

## 10. Assignment (due before Day 34)

1. Add a CSV data file with 5 search words and their expected result counts, and run your search request data-driven (`--iteration-data` in Newman).
2. Find two behaviours in ShopEasy's API you think are wrong or unclear (read [requirements.md](../../Real-Time-Project/docs/requirements.md)), and write them up as bug reports or questions.
3. Write 10 API test scenarios (positive, negative, auth, business rules) for ShopEasy's `POST /api/orders`.

## 11. Quiz

<details><summary>1. What is the difference between PUT and PATCH?</summary>

PUT replaces the whole resource (send all fields); PATCH updates only the fields you send.

</details>

<details><summary>2. What is the difference between 401 and 403?</summary>

401: not authenticated (no or invalid credentials). 403: authenticated, but not allowed to do this.

</details>

<details><summary>3. Which methods are idempotent?</summary>

GET, PUT and DELETE (also HEAD and OPTIONS). POST is not.

</details>

<details><summary>4. A bad input returns 500. Is that a bug?</summary>

Yes. Invalid input should produce a 4xx with a clear message; 500 means the server failed to handle it.

</details>

<details><summary>5. How do you find the API behind a page without documentation?</summary>

DevTools > Network, filter Fetch/XHR, and read each call's method, URL, headers, status and response.

</details>

<details><summary>6. How do you pass a value from one Postman request to the next?</summary>

Save it in a test script with `pm.environment.set("name", value)` and use `{{name}}` in the next request.

</details>

<details><summary>7. What is Newman for?</summary>

Running a Postman collection from the command line, so it can run in CI and produce reports.

</details>

## 12. Interview questions with model answers

<details><summary>1. What do you test in an API?</summary>

Status codes, response body values and types, schema, headers, negative inputs, authentication and authorisation, business rules, response time, and full CRUD flows, including that deleted data is really gone.

</details>

<details><summary>2. Why test at the API level instead of only the UI?</summary>

API tests are faster, more stable and find bugs closer to their source. They cover business logic and error handling that the UI may hide, and they can run before the UI exists.

</details>

<details><summary>3. Postman or code for API testing?</summary>

Both, for different jobs. Postman to explore new endpoints, reproduce bugs and share requests with developers, with collections, environments and test scripts, run in CI with Newman when a team wants it. Code (Playwright's `APIRequestContext` with Pytest) for the regression suite: reviewed like other code, fixtures that create and clean up data, schema validation, and the same report and CI job as the UI tests.

</details>

<details><summary>4. Explain common status codes.</summary>

200 OK, 201 Created, 204 No Content, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 422 validation error, 429 rate limit, 500 server error, 503 service unavailable.

</details>

<details><summary>5. How do you handle authentication in API tests?</summary>

Get a token from the auth endpoint once (in a fixture), and send it in the Authorization header or cookie. Also test without a token, with an expired token and with a token for the wrong user.

</details>

## 13. Recap

1. APIs carry most business logic; test them directly.
2. Methods: GET read, POST create, PUT replace, PATCH update, DELETE remove.
3. 2xx success, 4xx client error, 5xx server error; 500 on bad input is a bug.
4. DevTools' Network tab and the OpenAPI document show you the API to test.
5. Postman to explore and share: collections, environments, variables, tests, the runner and Newman.
