# ShopEasy: the application under test

A small but complete online shop built with FastAPI, Jinja templates, plain JavaScript and SQLite. One command starts it; nothing else to install.

```bash
pip install -r requirements.txt
python -m shopeasy_app --reset            # http://127.0.0.1:8000   (--reset loads fresh seed data)
python -m shopeasy_app --port 8001        # another port
pytest                                     # the developers' 26 unit tests
```

## Pages

| Page | What to test there |
| --- | --- |
| `/login`, `/register` | Forms, validation messages, locked account, redirect back after login |
| `/products` | List loaded by JavaScript from the API (spinner, error state, retry), search, filter, sort, pages |
| `/products/{id}` | Details, stock, quantity, reviews |
| `/cart` | Quantities, remove with a confirm dialog, coupon, delivery options, totals, badge |
| `/checkout` | Address and payment validation, fields that appear per payment method, double-submit protection |
| `/orders`, `/orders/{number}` | History, cancel (dialog), return, CSV download |
| `/profile` | File upload with type and size rules |
| `/admin` | Admin only: product table with a modal dialog, order status buttons |
| `/help` | A help assistant inside an iframe, FAQ, terms in a new tab |

## REST API

Interactive documentation: http://127.0.0.1:8000/docs (OpenAPI file: `/openapi.json`, which Postman can import).

```bash
# log in and use the token
curl -s -X POST http://127.0.0.1:8000/api/auth/login -H "Content-Type: application/json" \
     -d '{"email": "asha@shopeasy.test", "password": "Passw0rd!"}'
curl -s http://127.0.0.1:8000/api/cart -H "Authorization: Bearer <token>"
```

| Area | Endpoints |
| --- | --- |
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/me` |
| Products | `GET /api/products?q=&category=&sort=&page=`, `GET /api/products/{id}`, `POST`, `PUT`, `PATCH`, `DELETE` (admin), `POST /api/products/{id}/reviews` |
| Cart | `GET /api/cart`, `POST /api/cart/items`, `PATCH` and `DELETE /api/cart/items/{product_id}`, `POST` and `DELETE /api/cart/coupon`, `PUT /api/cart/delivery` |
| Orders | `POST /api/orders`, `GET /api/orders`, `GET /api/orders/{number}`, `POST .../cancel`, `POST .../return`, `PATCH .../status` (admin) |
| Test support | `POST /api/test/reset`, `POST /api/test/orders/{number}/delivered?days_ago=N` (test mode only) |

Every error has the same shape: `{"error": {"code": "not_enough_stock", "message": "Only 2 left in stock.", "field": "quantity"}}`.

## Settings (environment variables)

| Variable | Default | Meaning |
| --- | --- | --- |
| `SHOPEASY_PORT` | 8000 | Port |
| `SHOPEASY_DB` | `shopeasy.db` here | Database file |
| `SHOPEASY_TEST_MODE` | 1 | Turns the `/api/test/...` endpoints on (never on in production) |
| `SHOPEASY_BUGS` | 0 | 1 switches on 7 deliberate bugs ([../docs/bugs-mode.md](../docs/bugs-mode.md)) |
| `SHOPEASY_LATENCY_MS` | 300 | Extra delay on the product list API, so loading states are visible |

## Code map

| File | What it does |
| --- | --- |
| `shopeasy_app/services.py` | Every business rule (read it next to [../docs/requirements.md](../docs/requirements.md)) |
| `shopeasy_app/main.py` | Pages and API routes |
| `shopeasy_app/db.py` | Database tables and seed data |
| `shopeasy_app/static/app.js` | The browser code (calls the API) |
| `shopeasy_app/templates/` | The HTML pages: labels, roles and `data-testid` attributes for good locators |
