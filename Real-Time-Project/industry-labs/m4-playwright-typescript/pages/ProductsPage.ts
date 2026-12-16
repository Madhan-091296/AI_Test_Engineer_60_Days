import { expect, type Locator, type Page } from '@playwright/test';
import { BasePage } from './BasePage';

export class ProductsPage extends BasePage {
  readonly searchBox: Locator;
  readonly searchButton: Locator;
  readonly names: Locator;
  readonly resultCount: Locator;
  readonly loading: Locator;

  constructor(page: Page) {
    super(page, '/products');
    this.searchBox = page.getByLabel('Search products');
    this.searchButton = page.getByRole('button', { name: 'Search' });
    this.names = page.getByTestId('product-name');
    this.resultCount = page.getByTestId('result-count');
    this.loading = page.getByTestId('loading');
  }

  /** The list loads through the API after the page opens: wait for the result line, not a fixed time. */
  async waitForResults(): Promise<void> {
    await expect(this.loading).toBeHidden();
    await expect(this.resultCount).toBeVisible();
  }

  async open(): Promise<this> {
    await super.open();
    await this.waitForResults();
    return this;
  }

  async search(text: string): Promise<void> {
    await this.searchBox.fill(text);
    await this.searchButton.click();
    await this.waitForResults();
  }

  async addToCart(productName: string): Promise<void> {
    const card = this.page.getByTestId('product-card')
      .filter({ has: this.page.getByRole('heading', { name: productName, exact: true }) });
    await card.getByRole('button', { name: 'Add to cart' }).click();
  }
}
