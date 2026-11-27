# Lab 04 - Resilience, Timeout Budgets & Circuit Breaker (Tenacity)

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / `tenacity` / `requests` / `responses` / `pytest-bdd` / `ruff`  
**Estimated Duration:** 30 minutes (20 min Mission + 10 min Masterclass)

---

## 🎯 Lab Objectives

In this laboratory, you will tackle one of the most dangerous failure modes in Distributed Systems: **Cascading Failure**.

[`CheckoutService`](checkout_service.py) depends on an external **Anti-Fraud** API. When that partner experiences severe latency spikes (e.g., 10s per request), callers without strict **Timeout Budgets** exhaust threads/workers, saturate connection pools, and bring down the entire checkout service.

By the end of this lab, you will be able to:
1. Diagnose permissive timeout bottlenecks (`timeout=30`) using deterministic network lag simulation with `responses.add_callback` and `time.sleep()`.
2. Configure **Timeout Budgets**, **Exponential Backoff Retries**, and **Safe Fallback** using `tenacity` (`@retry`).
3. Apply the **module-level scope rule** for `retry_error_callback` functions referenced inside class method decorators.
4. Verify fail-fast SLA compliance (`< 1.0s`) and graceful degradation (`"MANUAL_REVIEW"`) with **`pytest`** and **`ruff`**.

**Success Criterion:** Run `pytest test_checkout.py -v` and achieve **100% passing tests (1 passed)** in under `1.0s` after implementing the resilience shield.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`checkout_service.py`](checkout_service.py): Legacy vulnerable service configured with `timeout=30`.
  * [`resilience.feature`](resilience.feature): BDD specification requiring `< 1.0s` response time and `"MANUAL_REVIEW"` status.
  * [`test_checkout.py`](test_checkout.py): BDD step definitions using `responses.add_callback` to simulate real network latency.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup and Red Baseline (Chaos Installed)

1. Open the integrated terminal (`Ctrl + ~` or `Ctrl + J`) and navigate to the Lab 04 folder:
   ```bash
   cd lab04-resiliencia
   ```
2. Run the initial BDD suite and observe the simulated freeze:
   ```bash
   pytest test_checkout.py -v
   ```

#### Expected Terminal Output:
```text
test_checkout.py::test_antifraud_resilience FAILED                       [100%]
AssertionError: System too slow: 2.005s
```

> [!NOTE]
> Inside [`test_checkout.py`](test_checkout.py), the `responses.add_callback` handler inspects the `timeout` parameter passed to `requests.get`. While `checkout_service.py` keeps `timeout=30`, the mock server sleeps for `2.0s` (`time.sleep(2.0)`) and returns `200 OK`, failing both the latency SLA (`< 1.0s`) and the fallback status assertion.

---

### Step 2: Calculating the Timeout Budget

Before writing code, verify the math behind the `< 1.0s` SLA defined in [`resilience.feature`](resilience.feature):

* Using `3` attempts (`stop_after_attempt(3)`) with `timeout=0.2s` per attempt:
  * Worst-case network wait: `3 × 0.2s = 0.60s`.
* Adding a short **Exponential Backoff** (`wait_exponential(multiplier=0.05, min=0.05, max=0.2)`):
  * Wait between attempt 1→2 (`0.05s`) + attempt 2→3 (`0.10s`) = `0.15s`.
* **Maximum Total Budget:** `0.60s + 0.15s = 0.75s` (safely below `1.0s` even with OS scheduler jitter).

> [!WARNING]
> Setting `timeout=0.5s` across `3` attempts yields a `1.70s` total budget, which will still breach the `< 1.0s` SLA!

---

### Step 3: Implementing Timeout, Exponential Backoff & Fallback (`tenacity`)

1. **At module level in `checkout_service.py` (above the class):**
   Define budget constants, import `tenacity`, and declare the fallback handler.

   > [!IMPORTANT]
   > **Global Scope Rule in `tenacity`:** Functions passed to `retry_error_callback=...` inside a method's `@retry` decorator **must** live at module scope (outside the class). During class body evaluation, methods are not yet bound, so referencing a sibling method triggers `NameError` or signature mismatches.

   ```python
   import requests
   from tenacity import RetryCallState, retry, stop_after_attempt, wait_exponential

   DEFAULT_ANTIFRAUD_URL = "http://localhost:8080/v1/validate"
   FAST_TIMEOUT_SECONDS = 0.2


   def safe_fallback(retry_state: RetryCallState) -> dict[str, str | int]:
       """Return a safe degraded response when Anti-Fraud retries are exhausted."""
       _ = retry_state
       print("!!! ALERT: Anti-Fraud unstable. Triggering Safe Fallback !!!")
       return {
           "status": "MANUAL_REVIEW",
           "code": 202,
           "message": "Payment received. Queued for manual review due to partner instability.",
       }
   ```

2. **Decorate `process_payment` inside `CheckoutService`:**
   ```python
   @retry(
       stop=stop_after_attempt(3),
       wait=wait_exponential(multiplier=0.05, min=0.05, max=0.2),
       retry_error_callback=safe_fallback,
   )
   def process_payment(
       self,
       transaction: dict[str, str | float],
   ) -> dict[str, str | int]:
       """Process payment with fail-fast timeout, retries, and safe fallback."""
       _ = transaction
       response = requests.get(
           self.antifraud_url,
           timeout=FAST_TIMEOUT_SECONDS,
       )
       return response.json()
   ```

---

### Step 4: Final Verification (Green State & Linter)

Run the test suite and linter to confirm the **Red -> Green** transition:

```bash
pytest test_checkout.py -v
ruff check .
```

#### Expected Terminal Output:
```text
test_checkout.py::test_antifraud_resilience PASSED                       [100%]

1 passed in 0.78s
All checks passed!
```

---

### 🧠 Reflection Challenge (Masterclass)
In this lab we combined `@retry` with Exponential Backoff and `retry_error_callback` to stay within a `< 1.0s` budget. Under heavy production traffic, why can naive retries still hammer a degraded Anti-Fraud service, and how does a stateful **Circuit Breaker (`CLOSED` / `OPEN` / `HALF-OPEN`)** prevent sending futile requests once an outage is detected?
