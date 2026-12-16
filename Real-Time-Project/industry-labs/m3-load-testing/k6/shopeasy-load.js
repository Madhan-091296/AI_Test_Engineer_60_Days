// Module 3: the same ShopEasy load test in k6 (JavaScript). Run:
//   k6 run -e BASE_URL=http://127.0.0.1:8000 k6/shopeasy-load.js
// k6 exits with code 99 when a threshold fails, so CI stops the pipeline.
import http from 'k6/http';
import { check, group, sleep } from 'k6';

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const JSON_HEADERS = { 'Content-Type': 'application/json' };

export const options = {
  scenarios: {
    shoppers: {
      executor: 'ramping-vus',            // ramp up, hold, ramp down
      startVUs: 0,
      stages: [
        { duration: '10s', target: 20 },
        { duration: '20s', target: 20 },
        { duration: '5s', target: 0 },
      ],
    },
  },
  thresholds: {                                            // the SLA, as code
    http_req_failed: ['rate<0.01'],                        // under 1% errors
    http_req_duration: ['p(95)<800'],                      // 95% of requests under 800 ms
    'http_req_duration{name:place_order}': ['p(95)<1500'], // checkout has its own target
    checks: ['rate>0.99'],
  },
};

// setup() runs once before the virtual users start: prepare test data.
export function setup() {
  const admin = http.post(`${BASE}/api/auth/login`,
    JSON.stringify({ email: 'admin@shopeasy.test', password: 'Admin@123' }), { headers: JSON_HEADERS }).json('token');
  const product = http.post(`${BASE}/api/products`, JSON.stringify({
    name: `Load Test Item ${Date.now()}`, category: 'Home', price: 199.0, stock: 1000000,
    description: 'Made for load tests.', final_sale: false,
  }), { headers: { ...JSON_HEADERS, Authorization: `Bearer ${admin}` } });
  return { productId: product.json('id') };
}

// Each virtual user logs in once (the first time its function runs) and keeps its token.
let token = null;

export default function (data) {
  if (!token) {
    const email = `k6.${__VU}.${Date.now()}@shopeasy.test`;
    http.post(`${BASE}/api/auth/register`, JSON.stringify({ name: 'Load Tester', email, password: 'Passw0rd!' }),
      { headers: JSON_HEADERS, tags: { name: 'register' } });
    token = http.post(`${BASE}/api/auth/login`, JSON.stringify({ email, password: 'Passw0rd!' }),
      { headers: JSON_HEADERS, tags: { name: 'login' } }).json('token');
  }
  const auth = { headers: { ...JSON_HEADERS, Authorization: `Bearer ${token}` } };

  group('browse', () => {
    const list = http.get(`${BASE}/api/products?page=1`, { tags: { name: 'list_products' } });
    check(list, { 'list is 200': (r) => r.status === 200, 'list has items': (r) => r.json('items').length > 0 });
    const id = Math.floor(Math.random() * 12) + 1;
    http.get(`${BASE}/api/products/${id}`, { tags: { name: 'view_product' } });   // one name for all ids
  });
  sleep(Math.random() * 2 + 1);                         // think time 1-3 s

  if (Math.random() < 0.3) {                            // 3 in 10 iterations buy something
    group('buy', () => {
      http.post(`${BASE}/api/cart/items`, JSON.stringify({ product_id: data.productId, quantity: 1 }),
        { ...auth, tags: { name: 'add_to_cart' } });
      const order = http.post(`${BASE}/api/orders`, JSON.stringify({
        full_name: 'Load Tester', phone: '9876543210', address: '12 MG Road', city: 'Bengaluru',
        state: 'Karnataka', pin: '560001', payment_method: 'upi', upi_id: 'load@okbank',
      }), { ...auth, tags: { name: 'place_order' } });
      check(order, { 'order is 201': (r) => r.status === 201, 'order has a number': (r) => String(r.json('number')).startsWith('SE-') });
    });
    sleep(1);
  }
}
