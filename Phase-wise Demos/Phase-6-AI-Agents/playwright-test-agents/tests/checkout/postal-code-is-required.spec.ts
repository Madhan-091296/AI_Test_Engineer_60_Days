// spec: specs/checkout-plan.md
// seed: tests/seed.spec.ts
import { test, expect } from '@playwright/test';
import { login } from '../helpers';

test.describe('Required fields', () => {
  test('Postal code is required', async ({ page }) => {
    await login(page);
    // 1. Add "Sauce Labs Backpack" to the cart, open the cart, click "Checkout"
    await page.getByTestId('add-to-cart-sauce-labs-backpack').click();
    await page.getByTestId('shopping-cart-link').click();
    await page.getByRole('button', { name: 'Checkout' }).click();
    // 2. Fill First Name "Asha" and Last Name "Rao", leave Zip/Postal Code empty
    await page.getByPlaceholder('First Name').fill('Asha');
    await page.getByPlaceholder('Last Name').fill('Rao');
    // 3. Click "Continue"
    await page.getByRole('button', { name: 'Continue' }).click();

    await expect(page.getByTestId('error')).toHaveText('Error: Postal Code is required');
    await expect(page).toHaveURL(/checkout-step-one/);
  });
});
