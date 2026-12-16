import { defineConfig, devices } from '@playwright/test';
import * as os from 'os';
import * as path from 'path';

// Playwright Test starts ShopEasy itself (webServer) and stops it after the run.
// PYTHON lets you point at your virtual environment's python; plain "python" works when it is on PATH.
const PORT = Number(process.env.SHOPEASY_PORT ?? 8100);
const BASE_URL = process.env.BASE_URL ?? `http://127.0.0.1:${PORT}`;

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,                       // tests in one file run in parallel too
  forbidOnly: !!process.env.CI,              // a forgotten test.only fails the CI run
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 2 : undefined,
  reporter: [['list'], ['html', { open: 'never' }]],
  timeout: 30_000,
  expect: { timeout: 7_000 },
  use: {
    baseURL: BASE_URL,
    testIdAttribute: 'data-testid',          // page.getByTestId('cart-row') finds data-testid="cart-row"
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] }, grepInvert: /@mobile/ },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] }, grepInvert: /@mobile/ },
    { name: 'mobile', use: { ...devices['Pixel 7'] }, grep: /@mobile/ },     // phone tests only
  ],
  webServer: process.env.BASE_URL ? undefined : {
    command: `${process.env.PYTHON ?? 'python'} -m shopeasy_app --port ${PORT} --reset`,
    cwd: path.join(__dirname, '..', '..', 'shopeasy-app'),
    url: `${BASE_URL}/api/health`,
    reuseExistingServer: !process.env.CI,
    timeout: 60_000,
    env: {
      SHOPEASY_DB: path.join(os.tmpdir(), 'shopeasy-playwright-ts.db'),   // never touch your practice database
      SHOPEASY_TEST_MODE: '1',
      SHOPEASY_BUGS: process.env.BUGS_MODE ? '1' : '0',
    },
  },
});
