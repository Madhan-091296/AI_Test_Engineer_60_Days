import { expect, test } from '../fixtures/shop';

test.describe('Cart and FIRST10', () => {
  const examples = [
    { product: 'Wireless Mouse', quantity: 1, discount: '- Rs 79.90', total: 'Rs 719.10' },
    { product: 'Mechanical Keyboard', quantity: 1, discount: '- Rs 200.00', total: 'Rs 3,299.00' },   // capped
  ];
  for (const { product, quantity, discount, total } of examples) {
    test(`FIRST10 on ${quantity} x ${product} @smoke`, async ({ customerApi, cartPage }) => {
      await customerApi.addToCart(await customerApi.productId(product), quantity);   // set-up through the API
      await cartPage.open();
      await cartPage.applyCoupon('FIRST10');                                        // behaviour through the UI
      await expect(cartPage.discount).toHaveText(discount);
      await expect(cartPage.total).toHaveText(total);
    });
  }

  test('express delivery adds Rs 149', async ({ customerApi, cartPage }) => {
    await customerApi.addToCart(await customerApi.productId('Clean Code'));
    await cartPage.open();
    await cartPage.express.check();
    await expect(cartPage.total).toHaveText('Rs 748.00');
  });

  test('adding from the product list shows in the cart', async ({ customerPage, productsPage, cartPage }) => {
    await productsPage.open();
    await productsPage.search('mug');
    await expect(productsPage.names).toHaveText(['Ceramic Coffee Mug']);
    await productsPage.addToCart('Ceramic Coffee Mug');
    await expect(productsPage.toast).toContainText('added');
    await cartPage.open();
    await expect(cartPage.rows).toHaveCount(1);
    expect(customerPage.url()).toContain('/cart');
  });
});
