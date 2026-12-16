// spec: specs/checkout-plan.md
// seed: tests/seed.spec.ts
import { test, expect } from '@playwright/test';
import { login, goToOverview } from '../helpers';

test.describe('Navigation', () => {
  test('Cancel on the overview returns to Products', async ({ page }) => {
    await login(page);
    // 1. Add "Sauce Labs Backpack", open the cart, click "Checkout", fill valid details, click "Continue"
    await page.getByTestId('add-to-cart-sauce-labs-backpack').click();
    await goToOverview(page);
    // 2. Click "Cancel"
    await page.getByRole('button', { name: 'Cancel' }).click();

    await expect(page.getByTestId('title')).toHaveText('Products');
    await expect(page.getByTestId('shopping-cart-badge')).toHaveText('1');
  });
});
