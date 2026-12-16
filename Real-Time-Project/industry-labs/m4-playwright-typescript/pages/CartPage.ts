import { type Locator, type Page } from '@playwright/test';
import { BasePage } from './BasePage';

export class CartPage extends BasePage {
  readonly rows: Locator;
  readonly couponInput: Locator;
  readonly applyButton: Locator;
  readonly couponMessage: Locator;
  readonly discount: Locator;
  readonly total: Locator;
  readonly express: Locator;

  constructor(page: Page) {
    super(page, '/cart');
    this.rows = page.getByTestId('cart-row');
    this.couponInput = page.getByLabel('Coupon code');
    this.applyButton = page.getByRole('button', { name: 'Apply' });
    this.couponMessage = page.getByTestId('coupon-message');
    this.discount = page.getByTestId('summary-discount');
    this.total = page.getByTestId('summary-total');
    this.express = page.getByLabel('Express');
  }

  async applyCoupon(code: string): Promise<void> {
    await this.couponInput.fill(code);
    await this.applyButton.click();
  }
}
