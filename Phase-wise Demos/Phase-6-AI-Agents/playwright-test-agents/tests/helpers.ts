// Shared steps. Generated tests often repeat these; refactoring them into helpers is part of reviewing
// agent output (see the README, "Review what the agents produced").
import { Page, expect } from '@playwright/test';

export async function login(page: Page, user = 'standard_user') {
  await page.goto('/');
  await page.getByPlaceholder('Username').fill(user);
  await page.getByPlaceholder('Password').fill('secret_sauce');
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page.getByTestId('title')).toHaveText('Products');
}

export async function goToOverview(page: Page) {
  await page.getByTestId('shopping-cart-link').click();
  await page.getByRole('button', { name: 'Checkout' }).click();
  await page.getByPlaceholder('First Name').fill('Asha');
  await page.getByPlaceholder('Last Name').fill('Rao');
  await page.getByPlaceholder('Zip/Postal Code').fill('560001');
  await page.getByRole('button', { name: 'Continue' }).click();
}
