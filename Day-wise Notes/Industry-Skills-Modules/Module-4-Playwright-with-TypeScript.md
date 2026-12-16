# Module 4: Playwright with TypeScript

AI Test Engineer Course · Industry Skills Modules · Take after Day 32 (or any time after Phase 4)

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

You learned Playwright in Python. Many job postings ask for "Playwright with TypeScript" because Playwright Test, its TypeScript test runner, is the most widely used flavour. The good news: the Playwright ideas are identical (locators, auto-waiting, web-first assertions, contexts, routing, tracing). Today you learn the TypeScript you need, then build the ShopEasy framework again in Playwright Test: config, page objects, custom fixtures, data-driven tests, API tests, network mocking, projects for several browsers and a phone, and the HTML report.

| Block | Time | What happens |
| --- | --- | --- |
| TypeScript for testers | 45 min | Types, `const`, arrow functions, `async`/`await`, classes, imports, objects and arrays |
| Playwright Test | 45 min | Config, `test`/`expect`, fixtures, projects, `webServer`, reporters, tags |
| Hands-on lab | 90 min | 23 tests on ShopEasy in Chromium, Firefox and a Pixel 7; type checking; bugs mode |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Read and write the TypeScript used in test code, including `async`/`await`.
2. Translate any Python Playwright test from this course into TypeScript.
3. Configure Playwright Test: base URL, test id attribute, retries, workers, traces, projects and a web server.
4. Write page objects and custom fixtures with `test.extend`.
5. Write data-driven, API and network-mocking tests in TypeScript.
6. Run by tag, by project and in CI, and read the HTML report and traces.

**Before you start.** Days 19 to 31 done. Node.js 18 or later (`node --version`). The ShopEasy app's Python environment (the config starts ShopEasy for you).

## At work: where today's skill is used

> 🏢 **At work.** A tester with two years of Python Playwright joins a team whose web app is written in React and TypeScript. The front-end developers want the end-to-end tests in the same language and repository, so they can run and fix them too. In her first week she ports the login and checkout tests; because the Playwright API is the same, the work is mostly syntax. In month two the developers start adding tests themselves.

## 1. TypeScript for testers

> 💡 **In plain words:** TypeScript is JavaScript with labels on every box: "this holds a number", "this holds a page". The labels let your editor catch mistakes before you run anything.

You need only a small part of the language for tests:

```typescript
// variables: const (never reassigned) and let (can change). No "var".
const product = 'Wireless Mouse';          // type string, inferred
let quantity: number = 1;                  // type written out
quantity = 2;

// template strings use backticks and ${...}, like Python f-strings
const message = `${quantity} x ${product}`;

// objects and arrays
const customer = { name: 'Asha', email: 'asha@shopeasy.test' };
const prices: number[] = [799, 3499, 599];
const cases = [
  { code: 'FIRST10', valid: true },
  { code: 'SAVE50', valid: false },
];

// a type describes the shape of an object
type Customer = { name: string; email: string; token?: string };   // ? = optional

// functions: arrow style is the most common in tests
const total = (price: number, qty: number): number => price * qty;

// classes: page objects
class LoginPage {
  constructor(readonly page: Page) {}      // "readonly page" creates this.page for you
}

// imports and exports between files
import { test, expect } from '@playwright/test';
export class CartPage { /* ... */ }
```

### async and await: the one thing to really understand

Python's sync API waits for each call for you. In TypeScript, Playwright calls return a **Promise** (a result that arrives later), and you must `await` it:

```typescript
await page.goto('/products');                        // wait for navigation
await page.getByLabel('Email').fill('asha@shopeasy.test');
await expect(page.getByTestId('user-name')).toHaveText('Hi, Asha');
const count = await page.getByTestId('product-card').count();
```

Any function that uses `await` must be marked `async`. **Forgetting `await` is the most common TypeScript test bug:** the line starts, the test moves on without waiting, and you get random failures or a test that passes without checking anything. Teams switch on the lint rule `@typescript-eslint/no-floating-promises` to catch it.

What does **not** need `await`: creating locators (`page.getByRole(...)` only describes an element) and `expect` on plain values (`expect(total).toBe(5)`).

## 2. Python to TypeScript: a translation table

| Python (this course) | TypeScript (Playwright Test) |
| --- | --- |
| `def test_login(page):` | `test('login', async ({ page }) => { ... })` |
| `page.goto("/cart")` | `await page.goto('/cart')` |
| `page.get_by_role("button", name="Log in")` | `page.getByRole('button', { name: 'Log in' })` |
| `page.get_by_label("Email").fill("a@b.c")` | `await page.getByLabel('Email').fill('a@b.c')` |
| `page.get_by_test_id("cart-row")` | `page.getByTestId('cart-row')` |
| `expect(locator).to_have_text("Rs 599.00")` | `await expect(locator).toHaveText('Rs 599.00')` |
| `expect(locator).to_be_visible()` | `await expect(locator).toBeVisible()` |
| `expect(page).to_have_url(re.compile("/cart"))` | `await expect(page).toHaveURL(/\/cart/)` |
| `assert total == 5` | `expect(total).toBe(5)` |
| `assert "SE-" in number` | `expect(number).toContain('SE-')` |
| `locator.filter(has=...)` | `locator.filter({ has: ... })` |
| `@pytest.fixture` | `test.extend({ name: async ({}, use) => { ... await use(value) } })` |
| `yield value` in a fixture | `await use(value)`; code after it is the tear-down |
| `@pytest.mark.parametrize` | a `for` loop that creates `test(...)` calls |
| `@pytest.mark.smoke` / `-m smoke` | `@smoke` in the title / `--grep @smoke` |
| `pytest.skip("reason")` | `test.skip(condition, 'reason')` |
| `conftest.py` | `fixtures/*.ts` (imported) and `playwright.config.ts` |
| `pytest.ini` / `pyproject.toml` | `playwright.config.ts` |
| `pytest -n 4` (xdist) | built in: `workers: 4`, `fullyParallel: true` |
| `--browser firefox` | `projects` in the config, `--project=firefox` |
| `--tracing retain-on-failure` | `use: { trace: 'retain-on-failure' }` |
| `playwright.request.new_context()` / `api.post(...)` | the built-in `request` fixture: `await request.post(...)` |
| `response.json()` | `await response.json()` |
| `page.route("**/api/*", handler)` | `await page.route('**/api/*', route => ...)` |
| `snake_case` names | `camelCase` names |

## 3. Playwright Test: the runner

> 💡 **In plain words:** in Python, pytest is the runner and Playwright is a library. In TypeScript, Playwright brings its own runner, Playwright Test, with parallel runs, retries, projects, fixtures and an HTML report built in.

### The config

[playwright.config.ts](../../Real-Time-Project/industry-labs/m4-playwright-typescript/playwright.config.ts):

```typescript
export default defineConfig({
  testDir: './tests',
  fullyParallel: true,                       // tests in one file run in parallel too
  forbidOnly: !!process.env.CI,              // a forgotten test.only fails the CI run
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: BASE_URL,
    testIdAttribute: 'data-testid',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] }, grepInvert: /@mobile/ },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] }, grepInvert: /@mobile/ },
    { name: 'mobile', use: { ...devices['Pixel 7'] }, grep: /@mobile/ },     // phone tests only
  ],
  webServer: {
    command: `${process.env.PYTHON ?? 'python'} -m shopeasy_app --port ${PORT} --reset`,
    cwd: path.join(__dirname, '..', '..', 'shopeasy-app'),
    url: `${BASE_URL}/api/health`,           // wait until this answers before running tests
    reuseExistingServer: !process.env.CI,
    env: { SHOPEASY_DB: path.join(os.tmpdir(), 'shopeasy-playwright-ts.db') },
  },
});
```

| Setting | What it does | Python equivalent in this course |
| --- | --- | --- |
| `webServer` | starts the app before the tests, stops it after | the framework's `AppServer` fixture |
| `projects` | the same tests in several browsers or devices | `--browser`, `browser_context_args` |
| `use.baseURL` | `page.goto('/cart')` works | the `base_url` fixture |
| `use.testIdAttribute` | which attribute `getByTestId` reads | `selectors.set_test_id_attribute` |
| `retries`, `trace`, `screenshot` | flake handling and evidence | `pytest-rerunfailures`, `--tracing`, the screenshot hook |

### Custom fixtures

[fixtures/shop.ts](../../Real-Time-Project/industry-labs/m4-playwright-typescript/fixtures/shop.ts) extends Playwright's `test` with ShopEasy fixtures, exactly like the Python framework's `conftest.py`:

```typescript
export const test = base.extend<ShopFixtures>({
  customer: async ({ request }, use) => {                 // a new customer per test
    const email = `ts.${randomUUID().slice(0, 8)}@shopeasy.test`;
    await request.post('/api/auth/register', { data: { name: 'Test Customer', email, password: PASSWORD } });
    const { token } = await (await request.post('/api/auth/login', { data: { email, password: PASSWORD } })).json();
    await use({ name: 'Test Customer', email, password: PASSWORD, token });
  },

  customerPage: async ({ page, customer, baseURL }, use) => {
    await page.context().addCookies([{ name: 'session', value: customer.token, url: baseURL! }]);
    await use(page);                                      // logged in without typing in the form
  },

  cartPage: async ({ customerPage }, use) => use(new CartPage(customerPage)),
});
```

Tests import this `test` instead of the one from `@playwright/test`, then ask for fixtures by name:

```typescript
import { expect, test } from '../fixtures/shop';

const examples = [
  { product: 'Wireless Mouse', quantity: 1, discount: '- Rs 79.90', total: 'Rs 719.10' },
  { product: 'Mechanical Keyboard', quantity: 1, discount: '- Rs 200.00', total: 'Rs 3,299.00' },
];
for (const { product, quantity, discount, total } of examples) {
  test(`FIRST10 on ${quantity} x ${product} @smoke`, async ({ customerApi, cartPage }) => {
    await customerApi.addToCart(await customerApi.productId(product), quantity);   // set-up through the API
    await cartPage.open();
    await cartPage.applyCoupon('FIRST10');                                        // behaviour through the UI
    await expect(cartPage.discount).toHaveText(discount);
    await expect(cartPage.total).toHaveText(total);
  });
}
```

## 4. Hands-on lab: ShopEasy in TypeScript (90 min)

The project is [industry-labs/m4-playwright-typescript](../../Real-Time-Project/industry-labs/m4-playwright-typescript/):

```
m4-playwright-typescript/
├── playwright.config.ts      # base URL, projects, webServer, reporters
├── fixtures/shop.ts          # customer, customerApi, customerPage, page-object fixtures; a small API client
├── pages/                    # BasePage, LoginPage, ProductsPage, CartPage
├── tests/
│   ├── login.spec.ts         # data-driven negative cases
│   ├── cart.spec.ts          # FIRST10 examples, express delivery, UI add-to-cart
│   ├── api.spec.ts           # the request fixture: no browser
│   └── network-and-mobile.spec.ts   # page.route mocking; a @mobile test for the Pixel 7 project
├── package.json              # scripts: test, test:smoke, report, typecheck
└── tsconfig.json
```

### Step 1: install and type-check (10 min)

```bash
cd Real-Time-Project/industry-labs/m4-playwright-typescript
npm install
npx playwright install          # browsers (already there if you installed them for Python 1.66)
npm run typecheck               # tsc --noEmit: finds type mistakes without running anything
```

When we built this lab, the type check caught a real mistake before any test ran:

```
fixtures/shop.ts(20,110): error TS2322: Type '{ Authorization: string; } | { Authorization?: undefined; }'
is not assignable to type '{ [key: string]: string; } | undefined'.
```

The `headers()` method sometimes returned an object without `Authorization`. Declaring the return type `Record<string, string>` fixed it. This is what types are for: the mistake is found in the editor, not at 2 a.m. in CI.

### Step 2: run everything (10 min)

ShopEasy is started for you by `webServer`. If `python` is not your ShopEasy environment's Python, set `PYTHON` first (PowerShell: `$env:PYTHON = "C:\path\to\.venv\Scripts\python.exe"`).

```bash
npx playwright test                       # 23 passed: chromium, firefox and the mobile project
npx playwright test --grep @smoke --project=chromium     # 4 passed
npx playwright show-report                # the HTML report
```

### Step 3: read a failure like a pro (15 min)

When we first ran this lab, one test failed:

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: "out_of_stock"
Received: "not_enough_stock"

   > 25 |     expect((await response.json()).error.code).toBe('out_of_stock');
```

The test assumed the wrong error code: ShopEasy says `out_of_stock` only when stock is zero, and `not_enough_stock` when you ask for more than is left. Before changing a test to match the app, **check the requirement**: here the app was right and the test was wrong. Make a test fail on purpose (change an expected total), run it, then open the trace:

```bash
npx playwright show-trace test-results/<failed-test-folder>/trace.zip
```

### Step 4: bugs mode (10 min)

```bash
# macOS/Linux:  BUGS_MODE=1 npx playwright test --project=chromium
# PowerShell:   $env:BUGS_MODE="1"; npx playwright test --project=chromium; Remove-Item Env:BUGS_MODE
```

Expected: 3 failed, 8 passed. The TypeScript suite catches bug 1 (no Rs 200 cap), bug 3 (case-sensitive search: "mug" finds nothing) and bug 5 (quantity above the stock). If ShopEasy from an earlier run is still up, stop it first: `reuseExistingServer` would reuse the normal app.

### Step 5: port a Python test yourself (45 min)

Port these Python tests from the [framework](../../Real-Time-Project/shopeasy-playwright-framework/) to TypeScript, using the translation table:

1. `tests/ui/test_checkout.py::test_cash_on_delivery_refused_from_5000`: add a `CheckoutPage` page object.
2. `tests/api/test_orders_api.py`: place an order with UPI, cancel it, cancel again (409).
3. One visual test with `await expect(page).toHaveScreenshot()`: run once to create the baseline, then again to compare (`--update-snapshots` to accept a change).

<details><summary>Answer for task 1</summary>

```typescript
// pages/CheckoutPage.ts
import { type Locator, type Page } from '@playwright/test';
import { BasePage } from './BasePage';

export type Address = { full_name: string; phone: string; address: string; city: string; state: string; pin: string };

export class CheckoutPage extends BasePage {
  readonly placeOrder: Locator;

  constructor(page: Page) {
    super(page, '/checkout');
    this.placeOrder = page.getByRole('button', { name: 'Place order' });
  }

  error(field: string): Locator {
    return this.page.getByTestId(`error-${field}`);
  }

  async fillAddress(a: Address): Promise<void> {
    await this.page.getByLabel('Full name', { exact: true }).fill(a.full_name);
    await this.page.getByLabel('Mobile number', { exact: true }).fill(a.phone);
    await this.page.getByLabel('Address', { exact: true }).fill(a.address);
    await this.page.getByLabel('City', { exact: true }).fill(a.city);
    await this.page.getByLabel('State').selectOption(a.state);
    await this.page.getByLabel('PIN code', { exact: true }).fill(a.pin);
  }
}
```

```typescript
// tests/checkout.spec.ts
import { expect, test } from '../fixtures/shop';
import { CheckoutPage } from '../pages/CheckoutPage';

test('cash on delivery is refused from Rs 5,000', async ({ customerApi, customerPage }) => {
  await customerApi.addToCart(await customerApi.productId('Noise Cancelling Headphones'));   // Rs 7,999
  const checkout = await new CheckoutPage(customerPage).open();
  await checkout.fillAddress({ full_name: 'Asha Rao', phone: '9876543210', address: '12 MG Road',
                               city: 'Bengaluru', state: 'Karnataka', pin: '560001' });
  await customerPage.getByRole('radio', { name: 'Cash on delivery' }).check();
  await checkout.placeOrder.click();
  await expect(checkout.error('payment_method')).toHaveText('Cash on delivery is only for orders under Rs 5,000.');
});
```

</details>

## 5. Playwright Test in CI

```yaml
# .github/workflows/e2e-ts.yml (example; adapt paths)
- uses: actions/setup-node@v4
  with: { node-version: 22 }
- uses: actions/setup-python@v5
  with: { python-version: '3.12' }
- run: pip install -r Real-Time-Project/shopeasy-app/requirements.txt
- run: npm ci
  working-directory: Real-Time-Project/industry-labs/m4-playwright-typescript
- run: npx playwright install --with-deps
  working-directory: Real-Time-Project/industry-labs/m4-playwright-typescript
- run: npx playwright test
  working-directory: Real-Time-Project/industry-labs/m4-playwright-typescript
  env: { CI: 'true' }
- uses: actions/upload-artifact@v4
  if: always()
  with: { name: playwright-report, path: Real-Time-Project/industry-labs/m4-playwright-typescript/playwright-report }
```

`CI=true` turns on retries and `forbidOnly`, and stops `reuseExistingServer`. For big suites, `--shard=1/4` splits the tests across four machines, and `npx playwright merge-reports` joins their reports.

## 6. Assignment (due before the next day)

1. Finish Step 5 tasks 2 and 3.
2. Add an `adminPage` fixture that logs in once through the form and saves `storageState` to a file, then reuses it (the TypeScript version of Day 27). Hint: Playwright Test's "setup project" pattern with `dependencies`.
3. Write a half-page "Python or TypeScript for our Playwright tests?" recommendation for a team whose app is a React front end and a Java back end.

## 7. Quiz

<details><summary>1. What happens if you forget <code>await</code> before <code>page.getByRole('button').click()</code>?</summary>

The click starts but the test does not wait for it, so the next line runs too early. You get random failures, or a test that ends before its checks run. Always await Playwright actions and web-first assertions.

</details>

<details><summary>2. Which lines need <code>await</code>: creating a locator, clicking, <code>expect(locator).toBeVisible()</code>, <code>expect(5).toBe(5)</code>?</summary>

Clicking and `expect(locator).toBeVisible()` (it retries until timeout, so it returns a Promise). Creating a locator and `expect` on a plain value do not.

</details>

<details><summary>3. What is the TypeScript version of a pytest fixture with <code>yield</code>?</summary>

A fixture in `test.extend`: code before `await use(value)` is the set-up, code after it is the tear-down.

</details>

<details><summary>4. How do you run the same tests in Chromium, Firefox and on a phone?</summary>

Define `projects` in `playwright.config.ts`, each with its own `use` (for example `devices['Pixel 7']`). Run all of them, or one with `--project=firefox`.

</details>

<details><summary>5. What does <code>webServer</code> do?</summary>

It starts the application before the tests (and waits for its URL to answer), then stops it after the run. With `reuseExistingServer` it uses an app that is already running instead.

</details>

<details><summary>6. How do you run only the smoke tests?</summary>

Put `@smoke` in their titles (or use `test('...', { tag: '@smoke' }, ...)`) and run `npx playwright test --grep @smoke`.

</details>

## 8. Interview questions with model answers

<details><summary>1. You know Playwright in Python. How quickly could you work in TypeScript?</summary>

Quickly: the Playwright API, locators, auto-waiting, assertions, contexts, routing and tracing are the same. The differences are syntax (camelCase, `await`, objects for options) and the runner: Playwright Test replaces pytest, with fixtures in `test.extend`, `projects` instead of browser flags, and built-in parallelism, retries and reporting. I would port a few existing tests first to learn the team's conventions.

</details>

<details><summary>2. How do you structure a Playwright Test framework?</summary>

`playwright.config.ts` for environments, projects, reporters and the web server; page objects in `pages/`; custom fixtures in `fixtures/` that create test data through the API and give logged-in pages; tests in `tests/` grouped by feature with tags; test data builders; a setup project that saves logged-in storage state; and CI with sharding, retries on CI only, traces on failure and the HTML report as an artifact.

</details>

<details><summary>3. What are Playwright Test fixtures and why use them instead of beforeEach?</summary>

Fixtures are named set-up and tear-down units that tests ask for by name. They are created only when a test needs them, can depend on each other, can be scoped per test or per worker, and keep tear-down next to set-up. `beforeEach` runs for every test in a block whether it needs the work or not, and shares state through outer variables.

</details>

<details><summary>4. How do you make a TypeScript Playwright suite fast in CI?</summary>

Run fully parallel with enough workers, shard across machines, set up data through the API instead of the UI, reuse logged-in storage state, mock slow third-party calls, run a tagged smoke set on every pull request and the full suite nightly, and keep traces only on failure.

</details>

## 9. Recap

1. TypeScript for tests: `const`, types, arrow functions, classes, imports, and `await` on every Playwright action and web-first assertion.
2. The Playwright API is the same; names become camelCase and options become objects.
3. Playwright Test is the runner: config, projects, `webServer`, retries, traces, HTML report.
4. Fixtures with `test.extend` replace `conftest.py`; a `for` loop replaces `parametrize`.
5. Type-check (`tsc --noEmit`) and read traces: let tools find mistakes for you.
