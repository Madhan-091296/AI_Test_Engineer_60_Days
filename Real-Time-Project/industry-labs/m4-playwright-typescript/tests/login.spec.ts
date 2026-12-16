import { expect, test } from '../fixtures/shop';

test.describe('Login', () => {
  test('a registered customer logs in @smoke', async ({ loginPage, customer }) => {
    await loginPage.open();
    await loginPage.login(customer.email, customer.password);
    await expect(loginPage.userName).toHaveText('Hi, Test');
  });

  // Data-driven: one test per row, like pytest.mark.parametrize
  const cases = [
    { title: 'wrong password', email: 'asha@shopeasy.test', password: 'Wrong123!', message: 'Email or password is incorrect.' },
    { title: 'locked account', email: 'locked@shopeasy.test', password: 'Passw0rd!', message: 'Your account is locked. Contact support.' },
  ];
  for (const { title, email, password, message } of cases) {
    test(`refuses: ${title}`, async ({ loginPage }) => {
      await loginPage.open();
      await loginPage.login(email, password);
      await expect(loginPage.error).toHaveText(message);
    });
  }
});
