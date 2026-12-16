import { expect, test } from '../fixtures/shop';

// API tests use the built-in "request" fixture: no browser is started.
test.describe('Products API', () => {
  test('lists products with paging @smoke', async ({ request }) => {
    const response = await request.get('/api/products', { params: { page: 1 } });
    expect(response.ok()).toBeTruthy();
    const body = await response.json();
    expect(body.items.length).toBeGreaterThan(0);
    expect(body.items[0]).toEqual(expect.objectContaining({ id: expect.any(Number), name: expect.any(String), price: expect.any(Number) }));
  });

  test('the cart needs a token', async ({ request, customer }) => {
    expect((await request.get('/api/cart')).status()).toBe(401);
    const mine = await request.get('/api/cart', { headers: { Authorization: `Bearer ${customer.token}` } });
    expect(mine.status()).toBe(200);
  });

  test('cannot add more than the stock', async ({ customerApi, request, customer }) => {
    const id = await customerApi.productId('Rain Jacket');           // 8 in stock
    const response = await request.post('/api/cart/items', {
      data: { product_id: id, quantity: 9 }, headers: { Authorization: `Bearer ${customer.token}` },
    });
    expect(response.status()).toBe(409);
    expect((await response.json()).error.code).toBe('not_enough_stock');
  });
});
