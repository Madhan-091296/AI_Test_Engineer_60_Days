import { type Locator, type Page } from '@playwright/test';

/** What every ShopEasy page shares: the page, the header greeting and the toast message. */
export class BasePage {
  readonly userName: Locator;
  readonly toast: Locator;

  constructor(readonly page: Page, readonly path: string = '/') {
    this.userName = page.getByTestId('user-name');
    this.toast = page.getByTestId('toast');
  }

  async open(): Promise<this> {
    await this.page.goto(this.path);
    return this;
  }
}
