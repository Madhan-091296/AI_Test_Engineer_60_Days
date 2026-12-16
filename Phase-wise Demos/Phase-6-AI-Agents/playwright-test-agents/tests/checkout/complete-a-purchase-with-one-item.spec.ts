// spec: specs/checkout-plan.md
// seed: tests/seed.spec.ts
// Example of the generator's output style: one test per file, a describe matching the plan group,
// the test title matching the scenario, and a comment with each plan step.
import { test, expect } from '@playwright/test';
import { login } from '../helpers';

test.describe('Checkout happy path', () => {
  test('Complete a purchase with one item', async ({ page }) => {
    await login(page);
    // 1. Click "Add to cart" on "Sauce Labs Backpack"
    await page.getByTestId('add-to-cart-sauce-labs-backpack').click();
    // 2. Click the cart icon
    await page.getByTestId('shopping-cart-link').click();
    // 3. Click "Checkout"
    await page.getByRole('button', { name: 'Checkout' }).click();
    // 4. Fill First Name "Asha", Last Name "Rao", Zip/Postal Code "560001"
    await page.getByPlaceholder('First Name').fill('Asha');
    await page.getByPlaceholder('Last Name').fill('Rao');
    await page.getByPlaceholder('Zip/Postal Code').fill('560001');
    // 5. Click "Continue"
    await page.getByRole('button', { name: 'Continue' }).click();
    // 6. Click "Finish"
    await page.getByRole('button', { name: 'Finish' }).click();

    await expect(page.getByRole('heading', { name: 'Thank you for your order!' })).toBeVisible();
    await expect(page.getByTestId('shopping-cart-badge')).toBeHidden();
  });
});
