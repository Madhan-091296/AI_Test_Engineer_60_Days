import { expect, test } from '../fixtures/shop';

test('shows an error and a retry button when the product API fails', async ({ page, productsPage }) => {
  // Mock the network, exactly like page.route in Python (Day 29)
  await page.route('**/api/products?*', (route) => route.fulfill({ status: 500, json: { error: { code: 'boom' } } }));
  await page.goto('/products');
  await expect(page.getByTestId('load-error')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
  await page.unroute('**/api/products?*');
  await page.getByRole('button', { name: 'Try again' }).click();
  await productsPage.waitForResults();
  await expect(productsPage.names.first()).toBeVisible();
});

test('the product list works on a phone @mobile', async ({ productsPage, isMobile }) => {
  expect(isMobile).toBe(true);                     // only the "mobile" project runs @mobile tests
  await productsPage.open();
  await expect(productsPage.names.first()).toBeVisible();
});
