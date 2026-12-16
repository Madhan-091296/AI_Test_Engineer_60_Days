// spec: specs/checkout-plan.md
// seed: tests/seed.spec.ts
import { test, expect } from '@playwright/test';
import { login, goToOverview } from '../helpers';

test.describe('Checkout happy path', () => {
  test('Overview shows correct totals', async ({ page }) => {
    await login(page);
    // 1. Add "Sauce Labs Backpack" ($29.99) and "Sauce Labs Bike Light" ($9.99) to the cart
    await page.getByTestId('add-to-cart-sauce-labs-backpack').click();
    await page.getByTestId('add-to-cart-sauce-labs-bike-light').click();
    // 2. Open the cart, click "Checkout", fill valid details, click "Continue"
    await goToOverview(page);

    await expect(page.getByTestId('subtotal-label')).toHaveText('Item total: $39.98');
    await expect(page.getByTestId('tax-label')).toHaveText('Tax: $3.20');
    await expect(page.getByTestId('total-label')).toHaveText('Total: $43.18');
  });
});
