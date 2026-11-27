# Lab 07 - Micro Frontends, `CustomEvent` Bus & FastAPI BFF

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / FastAPI / `httpx2` / JavaScript (`CustomEvent`) / `pytest`  
**Estimated Duration:** 30 minutes (20 min Mission + 10 min Masterclass)

---

## 🎯 Lab Objectives

In this laboratory, you will eliminate a **"Monolithic Front-end"** and excessive HTTP chattiness by pairing **Micro Frontends** decoupled through browser events with a FastAPI **BFF (Backend-For-Frontend)**.

Currently, inside *Frankenstein Store* ([`static/index.html`](static/index.html)):
* The **Catalog** fragment ([`static/catalog.js`](static/catalog.js)) fetches `/api/v1/catalog` without stock visibility and only logs to the console when **Add** is clicked.
* The **Cart** fragment ([`static/cart.js`](static/cart.js)) never hears about additions and stays empty.

By the end of this lab, you will be able to:
1. Migrate a front-end fragment to consume a consolidated **BFF** endpoint (`/api/bff/home`).
2. Decouple browser Micro Frontends using a native **Event Bus** via `window.dispatchEvent(new CustomEvent(...))`.
3. Implement independent event subscribers (`window.addEventListener("cart:add", ...)`) so Cart evolves without knowing Catalog internals.
4. Verify API contracts and static asset delivery with **`pytest`** (`TestClient`).

**Success Criterion:** Clicking **Add** in the browser updates the cart instantaneously with zero direct script coupling, and `pytest test_lab07.py -v` stays **100% green (3 passed)**.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`main.py`](main.py): FastAPI server exposing `/api/v1/catalog`, `/api/v1/inventory/{id}`, `/api/bff/home`, and static assets.
  * [`static/index.html`](static/index.html): HTML shell hosting the two independent fragments.
  * [`static/catalog.js`](static/catalog.js) and [`static/cart.js`](static/cart.js): Decoupled Micro Frontends.
  * [`test_lab07.py`](test_lab07.py): Contract test suite for API endpoints and static assets.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup and Diagnosing "Frankenstein Store"

1. Open the integrated terminal (`Ctrl + ~` or `Ctrl + J`) and navigate to the Lab 07 folder:
   ```bash
   cd lab07-microfrontends
   ```
2. Verify the baseline API and static asset contracts:
   ```bash
   pytest test_lab07.py -v
   ```
3. Start the FastAPI server to inspect the UI in your browser:
   ```bash
   uvicorn main:app --reload
   ```
4. Open `http://localhost:8000` (or the forwarded Codespaces URL). Click **Add** and notice in DevTools (`F12 > Console`) that the cart stays unchanged.

---

### Step 2: Optimizing Consumption via BFF (`static/catalog.js`)

The backend team already exposed the `GET /api/bff/home` aggregator in [`main.py`](main.py), returning a `showcase` list enriched with `stock`.

Update `renderCatalog()` inside [`static/catalog.js`](static/catalog.js):

```javascript
async function renderCatalog() {
    // Switch from /api/v1/catalog to the consolidated BFF endpoint
    const response = await fetch('/api/bff/home');
    const data = await response.json();

    const container = document.getElementById('showcase-list');
    container.innerHTML = '';

    // Note: BFF returns 'showcase' instead of 'products'
    data.showcase.forEach((p) => {
        const div = document.createElement('div');
        div.className = 'product';
        div.innerHTML = `
            <span><strong>${p.name}</strong> - $ ${p.price}<br>
            <span class="stock-tag">Status: ${p.stock}</span></span>
            <button onclick="addToCart('${p.name}', ${p.price})">Add</button>
        `;
        container.appendChild(div);
    });
}
```

---

### Step 3: Publishing Events to the Browser Bus (`static/catalog.js`)

Instead of calling a global cart function (which creates tight coupling), have Catalog dispatch a `CustomEvent` on `window`:

```javascript
function addToCart(name, price) {
    console.log(`[CATALOG] Dispatching cart:add event for: ${name}`);

    const event = new CustomEvent('cart:add', {
        detail: { name, price },
    });

    window.dispatchEvent(event);
}
```

---

### Step 4: Subscribing in the Cart Micro Frontend (`static/cart.js`)

Open [`static/cart.js`](static/cart.js) and register an independent listener for `'cart:add'`:

```javascript
// Cart is fully independent: it only listens for 'cart:add' events
window.addEventListener('cart:add', (event) => {
    const { name, price } = event.detail;
    console.log(`[CART] Received add notification: ${name}`);

    cart.items.push({ name, price });
    cart.total += price;
    updateCartUI();
});
```

---

### Step 5: Final Verification (Browser & API Contracts)

1. Reload the page (`F5`) and click **Add** on products — verify the cart list and total update immediately.
2. Run the automated test suite to confirm backend and static assets remain intact:

```bash
pytest test_lab07.py -v
```

#### Expected Terminal Output:
```text
test_lab07.py::test_api_v1_exists PASSED                                 [ 33%]
test_lab07.py::test_bff_endpoint_exists PASSED                           [ 66%]
test_lab07.py::test_static_files_loading PASSED                          [100%]

3 passed in 0.25s
```

---

### 🧠 Reflection Challenge (Masterclass)
1. **Team Autonomy:** How does `CustomEvent` allow the Catalog team to rewrite their fragment in React while the Cart team uses Vue or Vanilla JS without breaking integration?
2. **Global Event Bus Risks:** In large portals with dozens of Micro Frontends, what payload contract versioning (`event.detail` schema) and listener cleanup practices prevent silent integration failures?
