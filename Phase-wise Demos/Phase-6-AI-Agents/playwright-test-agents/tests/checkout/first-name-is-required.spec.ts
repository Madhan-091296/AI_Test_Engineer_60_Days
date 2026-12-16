// spec: specs/checkout-plan.md
// seed: tests/seed.spec.ts
import { test, expect } from '@playwright/test';
import { login } from '../helpers';

test.describe('Required fields', () => {
  test('First name is required (and checked first)', async ({ page }) => {
    await login(page);
    // 1. Add an item, open the cart, click "Checkout"
    await page.getByTestId('add-to-cart-sauce-labs-backpack').click();
    await page.getByTestId('shopping-cart-link').click();
    await page.getByRole('button', { name: 'Checkout' }).click();
    // 2. Leave all fields empty and click "Continue"
    await page.getByRole('button', { name: 'Continue' }).click();

    await expect(page.getByTestId('error')).toHaveText('Error: First Name is required');
  });
});
