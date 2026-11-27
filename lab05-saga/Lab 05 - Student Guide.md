# Lab 05 - SAGA Orchestration & Compensating Transactions

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / `pytest-bdd` / Gherkin / SAGA Pattern  
**Estimated Duration:** 30 minutes (20 min Mission + 10 min Masterclass)

---

## 🎯 Lab Objectives

In a monolithic database, atomicity is guaranteed via `COMMIT / ROLLBACK` (**ACID**). In microservice architectures (*Database per Service*), distributed transactions have no automatic cross-service rollback.

In this laboratory, [`SagaOrchestrator`](saga_service.py) charges the customer's card via `PaymentAPI`, but `InventoryAPI` fails with `InventoryUnavailableError` (Error 500). Without a **Compensating Transaction (SAGA)**, the customer stays charged without receiving the item.

By the end of this lab, you will be able to:
1. Diagnose partial failures and distributed state inconsistencies across microservices.
2. Implement an orchestrated **Compensating Transaction** by explicitly handling `InventoryUnavailableError`.
3. Account for **double-failure** edge cases (when the refund itself fails — requiring *Dead Letter Queue* / manual recovery).
4. Verify eventual consistency using **`pytest`** (`pytest-bdd`).

**Success Criterion:** Run `pytest test_saga.py -v` and achieve **100% passing tests (1 passed)** with final status `"CANCELLED_WITH_REFUND"`.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`saga_service.py`](saga_service.py): `PaymentAPI`, `InventoryAPI`, and `SagaOrchestrator` without compensation.
  * [`saga.feature`](saga.feature): BDD specification requiring `"CANCELLED_WITH_REFUND"` on inventory failure.
  * [`test_saga.py`](test_saga.py): BDD step definitions mapping unhandled domain exceptions to `"UNHANDLED_ERROR"`.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup and Red Baseline (Stuck Money)

1. Open the integrated terminal (`Ctrl + ~` or `Ctrl + J`) and navigate to the Lab 05 folder:
   ```bash
   cd lab05-saga
   ```
2. Run the initial BDD suite and observe the failure:
   ```bash
   pytest test_saga.py -v
   ```

#### Expected Terminal Output:
```text
test_saga.py::test_saga_compensation FAILED                              [100%]
AssertionError: Expected CANCELLED_WITH_REFUND but got UNHANDLED_ERROR
```

*`PaymentAPI.charge` succeeded, then `InventoryAPI.reserve` raised `InventoryUnavailableError`, crashing the orchestrator without refunding the customer.*

---

### Step 2: Implementing Compensating Orchestration (`SagaOrchestrator`)

1. Open [`saga_service.py`](saga_service.py) and replace `process_full_order` inside `SagaOrchestrator` to catch `InventoryUnavailableError` and trigger the compensating refund:

```python
    def process_full_order(
        self,
        order_id: str,
        amount: float,
        product_id: str,
    ) -> dict[str, str]:
        """Execute payment and inventory steps with compensating refund."""
        print(f"\n[SAGA] Starting processing for order {order_id}...")

        # Step 1: Charge customer (if this fails, nothing was charged yet)
        self.payment_api.charge(order_id, amount)

        # Step 2: Attempt inventory reservation with compensating rollback
        try:
            self.inventory_api.reserve(order_id, product_id)
            return {"status": "FULL_SUCCESS"}
        except InventoryUnavailableError as exc:
            print(f"[SAGA] Critical inventory failure detected: {exc}")
            print("[SAGA] Starting Compensating Transaction (Refund)...")
            refund_result = self.payment_api.refund(order_id, amount)

            if refund_result["status"] == "REFUNDED":
                return {
                    "status": "CANCELLED_WITH_REFUND",
                    "reason": "Out of stock",
                }
            # Worst-case scenario: refund also failed (requires DLQ/alerting)
            return {
                "status": "FATAL_INCONSISTENCY",
                "reason": "Refund failed",
            }
```

---

### Step 3: Final Verification (Green State)

Run the BDD tests:

```bash
pytest test_saga.py -v
```

#### Expected Terminal Output:
```text
test_saga.py::test_saga_compensation PASSED                              [100%]

1 passed in 0.03s
```

---

### 🧠 Reflection Challenge (Masterclass)
1. **Orchestration vs. Choreography:** Here we used a central **Orchestrator** (`SagaOrchestrator`). How would this exact workflow look under **Choreography** (domain events over Kafka/RabbitMQ), and what are the trade-offs in coupling and observability?
2. **Refund Idempotency:** If a network timeout happens right after `PaymentAPI.refund` executes and the orchestrator retries compensation, how does an **Idempotency Key** prevent refunding the customer twice?
