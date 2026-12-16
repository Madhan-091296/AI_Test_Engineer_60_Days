// HEALER PRACTICE 1: this test breaks because the "app changed" (wrong locators and an outdated label).
// Copy it into tests/checkout/ and ask the healer agent to fix it. It should update the locators and pass.
import { test, expect } from '@playwright/test';
import { login } from '../tests/helpers';

test.describe('Healer practice', () => {
  test('Add to cart updates the badge', async ({ page }) => {
    await login(page);
    await page.locator('#add-to-cart-backpack').click({ timeout: 5000 });          // id changed
    await expect(page.locator('.cart-badge')).toHaveText('1', { timeout: 5000 });   // class changed
  });
});
