// ShopEasy front end: plain JavaScript that calls the ShopEasy REST API.
const $ = (selector, root = document) => root.querySelector(selector);
const money = (n) => "Rs " + Number(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

async function api(method, url, body) {
  const response = await fetch(url, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
    credentials: "same-origin",
  });
  const text = await response.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = null; }
  if (!response.ok) {
    const error = new Error((data && data.error && data.error.message) || "Something went wrong. Please try again.");
    error.field = data && data.error && data.error.field;
    error.status = response.status;
    throw error;
  }
  return data;
}

function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === false || value === null || value === undefined) continue;
    node.setAttribute(key, value === true ? "" : value);
  }
  if (text !== undefined) node.textContent = text;     // textContent: product names can never inject HTML
  return node;
}

let toastTimer;
function toast(message) {
  const box = $("#toast");
  box.textContent = message;
  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { box.hidden = true; }, 3000);
}

async function refreshBadge(count) {
  if (!window.SHOPEASY.loggedIn) return;
  if (count === undefined) count = (await api("GET", "/api/cart")).item_count;
  const badge = $('[data-testid="cart-badge"]');
  if (!badge) return;
  badge.textContent = count;
  badge.hidden = count === 0;
}

// ---------------------------------------------------------------- products
function productsPage() {
  const form = $("#filters");
  const params = new URLSearchParams(location.search);
  let page = Number(params.get("page") || 1);
  for (const name of ["q", "category", "sort"]) if (params.get(name)) form.elements[name].value = params.get(name);

  let latest = 0;   // only the newest request may draw the list (an older, slower answer is ignored)
  async function load() {
    const requestId = ++latest;
    const query = new URLSearchParams({ q: form.q.value, category: form.category.value, sort: form.sort.value, page });
    history.replaceState(null, "", "/products?" + query);
    $("#loading").hidden = false;
    for (const id of ["#load-error", "#empty", "#pagination"]) $(id).hidden = true;
    $("#product-list").replaceChildren();
    $("#result-count").textContent = "";
    try {
      const data = await api("GET", "/api/products?" + query);
      if (requestId !== latest) return;
      render(data);
    } catch (error) {
      if (requestId === latest) $("#load-error").hidden = false;
    } finally {
      if (requestId === latest) $("#loading").hidden = true;
    }
  }

  function render(data) {
    $("#result-count").textContent = `${data.total} product${data.total === 1 ? "" : "s"}`;
    $("#empty").hidden = data.total !== 0;
    for (const p of data.items) {
      const card = el("li", { class: "product-card", "data-testid": "product-card" });
      const link = el("a", { href: `/products/${p.id}` });
      link.append(el("h2", { class: "product-name", "data-testid": "product-name" }, p.name));
      card.append(link, el("p", { class: "muted" }, p.category), el("p", { class: "price", "data-testid": "product-price" }, money(p.price)));
      const stockText = !p.in_stock ? "Out of stock" : p.stock <= 5 ? `Only ${p.stock} left` : "In stock";
      card.append(el("p", { class: p.in_stock ? "stock" : "stock out", "data-testid": "product-stock" }, stockText));
      if (p.final_sale) card.append(el("p", { class: "tag" }, "Final Sale"));
      const button = el("button", { type: "button", class: "primary", disabled: !p.in_stock }, "Add to cart");
      button.addEventListener("click", () => addToCart(p.id, p.name, 1));
      card.append(button);
      $("#product-list").append(card);
    }
    if (data.pages > 1) {
      $("#pagination").hidden = false;
      $("#page-info").textContent = `Page ${data.page} of ${data.pages}`;
      $("#prev-page").disabled = data.page <= 1;
      $("#next-page").disabled = data.page >= data.pages;
    }
  }

  form.addEventListener("submit", (e) => { e.preventDefault(); page = 1; load(); });
  form.sort.addEventListener("change", () => { page = 1; load(); });
  form.category.addEventListener("change", () => { page = 1; load(); });
  $("#prev-page").addEventListener("click", () => { page -= 1; load(); });
  $("#next-page").addEventListener("click", () => { page += 1; load(); });
  $("#retry").addEventListener("click", load);
  load();
}

async function addToCart(productId, name, quantity) {
  if (!window.SHOPEASY.loggedIn) {
    location.href = "/login?next=" + encodeURIComponent(location.pathname);
    return;
  }
  try {
    const cart = await api("POST", "/api/cart/items", { product_id: productId, quantity });
    toast(`${name} added to your cart`);
    refreshBadge(cart.item_count);
  } catch (error) {
    toast(error.message);
  }
}

function productPage() {
  const article = $("[data-product-id]");
  const id = Number(article.dataset.productId);
  const name = $('[data-testid="product-name"]').textContent;
  const add = $("#add-to-cart");
  if (add) add.addEventListener("click", () => addToCart(id, name, Number($("#quantity").value)));
  const form = $("#review-form");
  if (form) form.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("POST", `/api/products/${id}/reviews`, { rating: Number($("#rating").value) || null, comment: $("#comment").value });
      location.reload();
    } catch (error) {
      $("#review-message").textContent = error.message;
    }
  });
}

// ---------------------------------------------------------------- cart
function cartPage() {
  function render(cart) {
    $("#cart-empty").hidden = cart.items.length > 0;
    $("#cart-content").hidden = cart.items.length === 0;
    const rows = cart.items.map((item) => {
      const tr = el("tr", { "data-testid": "cart-row" });
      const nameCell = el("td");
      nameCell.append(el("a", { href: `/products/${item.product_id}` }, item.name));
      const select = el("select", { "aria-label": `Quantity for ${item.name}` });
      for (let n = 1; n <= Math.max(1, Math.min(10, item.stock)); n++) {
        select.append(el("option", { value: n, selected: n === item.quantity }, String(n)));
      }
      select.addEventListener("change", () => update(api("PATCH", `/api/cart/items/${item.product_id}`, { quantity: Number(select.value) })));
      const remove = el("button", { type: "button", class: "link-button", "aria-label": `Remove ${item.name}` }, "Remove");
      remove.addEventListener("click", () => {
        if (!confirm(`Remove ${item.name} from your cart?`)) return;
        update(api("DELETE", `/api/cart/items/${item.product_id}`), { skipBadge: window.SHOPEASY.bugs }); // BUG 7
      });
      const qtyCell = el("td");
      qtyCell.append(select);
      const actionCell = el("td");
      actionCell.append(remove);
      tr.append(nameCell, el("td", {}, money(item.price)), qtyCell, el("td", { "data-testid": "line-total" }, money(item.line_total)), actionCell);
      return tr;
    });
    $("#cart-rows").replaceChildren(...rows);
    $('[data-testid="summary-subtotal"]').textContent = money(cart.subtotal);
    $('[data-testid="summary-discount"]').textContent = cart.discount ? "- " + money(cart.discount) : money(0);
    $('[data-testid="summary-delivery"]').textContent = cart.delivery_fee ? money(cart.delivery_fee) : "Free";
    $('[data-testid="summary-total"]').textContent = money(cart.total);
    $("#coupon-applied").hidden = !cart.coupon;
    $("#coupon-name").textContent = cart.coupon || "";
    for (const radio of document.querySelectorAll('input[name="delivery"]')) radio.checked = radio.value === cart.delivery;
  }

  async function update(promise, { skipBadge = false } = {}) {
    try {
      const cart = await promise;
      render(cart);
      if (!skipBadge) refreshBadge(cart.item_count);
    } catch (error) {
      toast(error.message);
    }
  }

  $("#coupon-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    $("#coupon-message").textContent = "";
    try {
      render(await api("POST", "/api/cart/coupon", { code: $("#coupon").value }));
      $("#coupon").value = "";
    } catch (error) {
      $("#coupon-message").textContent = error.message;
    }
  });
  $("#remove-coupon").addEventListener("click", () => update(api("DELETE", "/api/cart/coupon")));
  for (const radio of document.querySelectorAll('input[name="delivery"]')) {
    radio.addEventListener("change", () => update(api("PUT", "/api/cart/delivery", { delivery: radio.value })));
  }
  update(api("GET", "/api/cart"));
}

// ---------------------------------------------------------------- checkout
function checkoutPage() {
  const form = $("#checkout-form");
  function showMethod() {
    const method = form.querySelector('input[name="payment_method"]:checked').value;
    for (const block of form.querySelectorAll("[data-method]")) block.hidden = block.dataset.method !== method;
  }
  for (const radio of form.querySelectorAll('input[name="payment_method"]')) radio.addEventListener("change", showMethod);
  showMethod();
  api("GET", "/api/cart").then((cart) => { $("#checkout-total").textContent = money(cart.total); });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    for (const p of form.querySelectorAll(".field-error")) p.textContent = "";
    $("#checkout-error").hidden = true;
    const data = Object.fromEntries(new FormData(form).entries());
    const button = $("#place-order");
    button.disabled = true;
    button.textContent = "Placing order...";
    try {
      const order = await api("POST", "/api/orders", data);
      location.href = `/orders/${order.number}?placed=1`;
    } catch (error) {
      const target = error.field && form.querySelector(`[data-testid="error-${error.field}"]`);
      if (target) {
        target.textContent = error.message;
        const input = form.elements[error.field];
        if (input && input.focus) input.focus();
      } else {
        $("#checkout-error").textContent = error.message;
        $("#checkout-error").hidden = false;
      }
      button.disabled = false;
      button.textContent = "Place order";
    }
  });
}

// ---------------------------------------------------------------- order
function orderPage() {
  const number = $("[data-order-number]").dataset.orderNumber;
  async function act(path, question) {
    if (question && !confirm(question)) return;
    try {
      await api("POST", `/api/orders/${number}/${path}`);
      location.reload();
    } catch (error) {
      $("#order-message").textContent = error.message;
    }
  }
  const cancel = $("#cancel-order");
  if (cancel) cancel.addEventListener("click", () => act("cancel", "Cancel this order?"));
  const ret = $("#return-order");
  if (ret) ret.addEventListener("click", () => act("return", "Request a return for this order?"));
}

// ---------------------------------------------------------------- admin
function adminPage() {
  const dialog = $("#product-dialog");
  async function loadProducts() {
    const all = [];
    for (let page = 1; ; page++) {
      const data = await api("GET", `/api/products?page=${page}`);
      all.push(...data.items);
      if (page >= data.pages) break;
    }
    $("#admin-products-rows").replaceChildren(...all.map((p) => {
      const tr = el("tr", { "data-testid": "admin-product-row" });
      const actions = el("td");
      const edit = el("button", { type: "button", "aria-label": `Edit ${p.name}` }, "Edit");
      edit.addEventListener("click", () => openDialog(p));
      const del = el("button", { type: "button", "aria-label": `Delete ${p.name}` }, "Delete");
      del.addEventListener("click", async () => {
        if (!confirm(`Delete ${p.name}? This cannot be undone.`)) return;
        await api("DELETE", `/api/products/${p.id}`);
        $("#admin-message").textContent = `${p.name} deleted.`;
        loadProducts();
      });
      actions.append(edit, del);
      tr.append(el("td", {}, p.name), el("td", {}, p.category), el("td", {}, money(p.price)), el("td", {}, String(p.stock)), actions);
      return tr;
    }));
  }
  async function loadOrders() {
    const orders = await api("GET", "/api/orders");
    const next = { Placed: "Shipped", Shipped: "Delivered" };
    $("#admin-orders-rows").replaceChildren(...orders.map((o) => {
      const tr = el("tr", { "data-testid": "admin-order-row" });
      const link = el("td");
      link.append(el("a", { href: `/orders/${o.number}` }, o.number));
      const actions = el("td");
      if (next[o.status]) {
        const button = el("button", { type: "button" }, `Mark as ${next[o.status]}`);
        button.addEventListener("click", async () => {
          await api("PATCH", `/api/orders/${o.number}/status`, { status: next[o.status] });
          $("#admin-message").textContent = `${o.number} is now ${next[o.status]}.`;
          loadOrders();
        });
        actions.append(button);
      }
      tr.append(link, el("td", {}, o.status), el("td", {}, money(o.total)), actions);
      return tr;
    }));
  }
  function openDialog(p) {
    $("#product-dialog-title").textContent = p ? `Edit ${p.name}` : "Add product";
    $("#p-id").value = p ? p.id : "";
    $("#p-name").value = p ? p.name : "";
    $("#p-category").value = p ? p.category : "Electronics";
    $("#p-price").value = p ? p.price : "";
    $("#p-stock").value = p ? p.stock : "";
    $("#p-description").value = p ? p.description : "";
    $("#p-final-sale").checked = p ? p.final_sale : false;
    $("#product-error").textContent = "";
    dialog.showModal();
  }
  $("#new-product").addEventListener("click", () => openDialog(null));
  $("#cancel-product").addEventListener("click", () => dialog.close());
  $("#product-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $("#p-id").value;
    const body = {
      name: $("#p-name").value, category: $("#p-category").value,
      price: $("#p-price").value === "" ? null : Number($("#p-price").value),
      stock: $("#p-stock").value === "" ? null : Number($("#p-stock").value),
      description: $("#p-description").value, final_sale: $("#p-final-sale").checked,
    };
    try {
      await api(id ? "PUT" : "POST", id ? `/api/products/${id}` : "/api/products", body);
      dialog.close();
      $("#admin-message").textContent = `${body.name} saved.`;
      loadProducts();
    } catch (error) {
      $("#product-error").textContent = error.message;
    }
  });
  loadProducts();
  loadOrders();
}

// ---------------------------------------------------------------- every page
document.addEventListener("DOMContentLoaded", () => {
  $("#year").textContent = new Date().getFullYear();
  const toggle = $(".menu-toggle");
  toggle.addEventListener("click", () => {
    const open = toggle.getAttribute("aria-expanded") !== "true";
    toggle.setAttribute("aria-expanded", String(open));
    document.body.classList.toggle("menu-open", open);
  });
  refreshBadge().catch(() => {});
  const pages = { products: productsPage, product: productPage, cart: cartPage, checkout: checkoutPage, order: orderPage, admin: adminPage };
  const init = pages[document.body.dataset.page];
  if (init) init();
});
