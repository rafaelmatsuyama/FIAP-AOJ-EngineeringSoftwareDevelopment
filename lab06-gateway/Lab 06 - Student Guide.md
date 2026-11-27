# Lab 06 - API Gateway, BFF Aggregation & Rate Limiting (`slowapi`)

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / FastAPI / `httpx` / `slowapi` / `pytest` / `ruff`  
**Estimated Duration:** 30 minutes (20 min Mission + 10 min Masterclass)

---

## 🎯 Lab Objectives

In this laboratory, you will solve two classic edge-layer challenges using an **API Gateway** and the **BFF (Backend-For-Frontend)** pattern in [`gateway.py`](gateway.py):

1. **Mobile Latency (Chattiness):** To render its home screen, a mobile app must query multiple microservices (`/users/me` and `/orders/recent`). Over 3G/4G networks, sequential round-trips inflate latency and drain battery.
2. **Bot Abuse (DDoS / Scraping):** The public `/prices/list` endpoint has no throttling, letting automated scripts hammer downstream databases.

By the end of this lab, you will be able to:
1. Build a **BFF** aggregator endpoint (`GET /mobile-home`) with parallel async fan-out using `httpx.AsyncClient` (`ASGITransport`) and `asyncio.gather`.
2. Enforce IP-based **Rate Limiting** (`5/second`) with `slowapi`, returning HTTP `429 Too Many Requests` during burst traffic.
3. Verify HTTP contracts and edge protection with **`pytest`** (`TestClient`) and **`ruff`**.

**Success Criterion:** Run `pytest test_gateway.py -v` and achieve **100% passing tests (4 passed)** with `/mobile-home` returning `200` and `/prices/list` blocking bots with `429`.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`gateway.py`](gateway.py): FastAPI service with internal microservice mocks (`/users/me`, `/orders/recent`) and an unprotected endpoint (`/prices/list`).
  * [`test_gateway.py`](test_gateway.py): Test suite with 2 green baseline contract tests and 2 red mission tests.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup and Red-Green Baseline

1. Open the integrated terminal (`Ctrl + ~` or `Ctrl + J`) and navigate to the Lab 06 folder:
   ```bash
   cd lab06-gateway
   ```
2. Run the initial test suite to observe the current state:
   ```bash
   pytest test_gateway.py -v
   ```

#### Expected Terminal Output:
```text
test_gateway.py::test_users_me_endpoint_available PASSED                 [ 25%]
test_gateway.py::test_recent_orders_endpoint_available PASSED            [ 50%]
test_gateway.py::test_mobile_home_success FAILED                         [ 75%]
test_gateway.py::test_rate_limit_blocking FAILED                         [100%]

2 failed, 2 passed in 0.45s
```

*Internal services respond with `200`, while `/mobile-home` returns `404` and `/prices/list` allows all 10 rapid calls through.*

---

### Step 2: Building the BFF Aggregator (`/mobile-home`)

At the top of [`gateway.py`](gateway.py), import `asyncio`, `time`, and `httpx`, then implement `GET /mobile-home`:

```python
import asyncio
import time

import httpx
```

```python
@app.get("/mobile-home")
async def bff_mobile_home() -> dict[str, object]:
    """Aggregate user profile and recent orders in a single BFF response."""
    print("[GATEWAY] Aggregating mobile home payload...")

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://testserver",
    ) as internal_client:
        res_user, res_orders = await asyncio.gather(
            internal_client.get("/users/me"),
            internal_client.get("/orders/recent"),
        )

    return {
        "user": res_user.json(),
        "orders": res_orders.json()["items"],
        "gateway_timestamp": time.time(),
    }
```

> [!TIP]
> Using `httpx.ASGITransport(app=app)` lets `TestClient` execute internal BFF sub-requests hermetically in memory (without needing a second terminal running `uvicorn`), while `asyncio.gather` fans out both requests concurrently.

---

### Step 3: Edge Protection with Rate Limiting (`slowapi`)

1. Add the imports and wire `Limiter` right after creating `app = FastAPI(...)` in `gateway.py`:
   ```python
   from fastapi import FastAPI, Request
   from slowapi import Limiter, _rate_limit_exceeded_handler
   from slowapi.errors import RateLimitExceeded
   from slowapi.util import get_remote_address

   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
   ```

2. Protect `/prices/list` with a **`5/second`** limit (note: `slowapi` requires `request: Request` in the route signature):
   ```python
   @app.get("/prices/list")
   @limiter.limit("5/second")
   async def list_prices(request: Request) -> dict[str, list[float] | str]:
       """Return catalog prices protected by a 5 req/s IP rate limit."""
       _ = request
       return {"prices": [10.0, 20.0, 30.0], "status": "protected"}
   ```

---

### Step 4: Final Verification (Green State & Linter)

Run the tests and linter:

```bash
pytest test_gateway.py -v
ruff check .
```

#### Expected Terminal Output:
```text
test_gateway.py::test_users_me_endpoint_available PASSED                 [ 25%]
test_gateway.py::test_recent_orders_endpoint_available PASSED            [ 50%]
test_gateway.py::test_mobile_home_success PASSED                         [ 75%]
test_gateway.py::test_rate_limit_blocking PASSED                         [100%]

4 passed in 0.45s
All checks passed!
```

*(Optional: to test interactively in a browser, run `uvicorn gateway:app --reload` and open `http://localhost:8000/docs`.)*

---

### 🧠 Reflection Challenge (Masterclass)
1. **Distributed Rate Limiting:** By default, `Limiter(key_func=get_remote_address)` stores counters in process RAM. If we scale our Gateway to **5 replicas** behind a Kubernetes Load Balancer, what happens to the `5/second` quota and why do we need a shared store such as **Redis**?
2. **Partial Degradation in BFF:** If `/orders/recent` fails or times out while `/users/me` succeeds with `200`, should the BFF fail the entire mobile screen with `500` or return the user profile alongside an empty orders list and a partial-degradation flag?
