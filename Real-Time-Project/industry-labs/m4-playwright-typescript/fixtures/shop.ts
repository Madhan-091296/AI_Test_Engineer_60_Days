import { test as base, expect, type APIRequestContext, type Page } from '@playwright/test';
import { randomUUID } from 'crypto';
import { CartPage } from '../pages/CartPage';
import { LoginPage } from '../pages/LoginPage';
import { ProductsPage } from '../pages/ProductsPage';

export const PASSWORD = 'Passw0rd!';

export type Customer = { name: string; email: string; password: string; token: string };

/** A small API client: the same idea as the Python framework's ShopEasyApi. */
export class ShopApi {
  constructor(private request: APIRequestContext, private token?: string) {}

  private headers(): Record<string, string> {
    return this.token ? { Authorization: `Bearer ${this.token}` } : {};
  }

  async addToCart(productId: number, quantity = 1) {
    const response = await this.request.post('/api/cart/items', { data: { product_id: productId, quantity }, headers: this.headers() });
    expect(response.status(), await response.text()).toBe(201);
    return response.json();
  }

  async productId(name: string): Promise<number> {
    const response = await this.request.get('/api/products', { params: { q: name } });
    const match = (await response.json()).items.find((p: { name: string }) => p.name === name);
    if (!match) throw new Error(`No product called ${name}`);
    return match.id;
  }
}

type ShopFixtures = {
  customer: Customer;          // a brand-new customer for this test, registered through the API
  customerApi: ShopApi;        // the API, as that customer
  customerPage: Page;          // a browser page already logged in as that customer
  loginPage: LoginPage;
  productsPage: ProductsPage;
  cartPage: CartPage;
};

export const test = base.extend<ShopFixtures>({
  customer: async ({ request }, use) => {
    const email = `ts.${randomUUID().slice(0, 8)}@shopeasy.test`;
    const registered = await request.post('/api/auth/register', { data: { name: 'Test Customer', email, password: PASSWORD } });
    expect(registered.status()).toBe(201);
    const { token } = await (await request.post('/api/auth/login', { data: { email, password: PASSWORD } })).json();
    await use({ name: 'Test Customer', email, password: PASSWORD, token });
  },

  customerApi: async ({ request, customer }, use) => {
    await use(new ShopApi(request, customer.token));
  },

  customerPage: async ({ page, customer, baseURL }, use) => {
    // log in with the API token as the session cookie, instead of typing in the form every time
    await page.context().addCookies([{ name: 'session', value: customer.token, url: baseURL! }]);
    await use(page);
  },

  loginPage: async ({ page }, use) => use(new LoginPage(page)),
  productsPage: async ({ page }, use) => use(new ProductsPage(page)),
  cartPage: async ({ customerPage }, use) => use(new CartPage(customerPage)),
});

export { expect };
