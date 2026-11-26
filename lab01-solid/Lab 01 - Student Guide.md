# Lab 01 - SOLID Refactoring & Strategy Pattern (ThunderMegazord)

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / `pytest` / `ruff` / `abc` (Strategy Pattern)  
**Estimated Duration:** 30 minutes

---

## 🎯 Lab Objectives

In this laboratory, you take on the role of a Senior Software Engineer working on a mission-critical order processing service. You inherited [`thundermegazord.py`](thundermegazord.py), a classic *God Class* that mixes input validation, pricing rules, regional shipping, persistence, and telemetry notifications in a single method — blocking safe team evolution.

By the end of this lab, you will be able to:
1. Diagnose violations of **SRP (Single Responsibility Principle)**, **OCP (Open-Closed Principle)**, and **DIP (Dependency Inversion Principle)**.
2. Extract infrastructure and I/O responsibilities (`OrderRepository`, `NotificationService`) while keeping the regression suite green.
3. Replace cascading `if/elif/else` branches with the **Strategy Pattern** backed by `abc.ABC`.
4. Verify behavioral parity and code hygiene using **`pytest`** and **`ruff`**.

**Success Criterion:** Run `pytest test_thundermegazord.py -v` and achieve **100% passing tests (3 passed)** after all refactorings.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`thundermegazord.py`](thundermegazord.py): Legacy *God Class* with deliberate SOLID violations.
  * [`test_thundermegazord.py`](test_thundermegazord.py): Baseline regression test suite.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup, Diagnosis, and Green Baseline

1. Open the integrated terminal (`Ctrl + ~` or `Ctrl + J`) and navigate to the Lab 01 folder:
   ```bash
   cd lab01-solid
   ```
2. Inspect [`thundermegazord.py`](thundermegazord.py) and spot the coupling points inside `process_central_command`.
3. Run the baseline tests before editing any production code:
   ```bash
   pytest test_thundermegazord.py -v
   ```

#### Expected Terminal Output:
```text
test_thundermegazord.py::test_order_processing_success PASSED
test_thundermegazord.py::test_order_processing_fails_without_items PASSED
test_thundermegazord.py::test_vip_south_order_calculation PASSED

3 passed in 0.02s
```

*Baseline green? Never refactor legacy code without a test safety net!*

---

### Step 2: Applying the Single Responsibility Principle (SRP)

`process_central_command` mixes business rules with simulated database persistence and email dispatch. Let's extract those I/O responsibilities into dedicated classes.

1. **Create the infrastructure classes at the top of `thundermegazord.py` (above `ThunderMegazord`):**
   ```python
   class OrderRepository:
       """Persist processed order records."""

       def save(self, final_amount: float) -> None:
           order_id = str(uuid.uuid4())[:8]
           print(f"[LOG] Saving data to memory crystal {order_id}...")
           print(f"[STATUS] Final Energy Required: $ {final_amount:.2f}")


   class NotificationService:
       """Dispatch order telemetry notifications."""

       def notify(self, email: str | None) -> None:
           if email:
               print(f"[SIGNAL] Sending telemetry to {email}...")
   ```

2. **Replace steps 4 and 5 inside `process_central_command`:**
   ```python
   OrderRepository().save(final_amount)
   NotificationService().notify(order_data.get("email"))
   ```

> [!NOTE]
> Preserve the exact string `[STATUS] Final Energy Required: $ {final_amount:.2f}` inside `OrderRepository.save`, since `test_vip_south_order_calculation` asserts this value in `stdout`.

3. Run `pytest test_thundermegazord.py -v` and verify all **3 tests** remain green.

---

### Step 3: Applying the Open-Closed Principle (OCP) — Discounts

Eliminate the `if/elif/else` discount block using the **Strategy Pattern**.

1. **Add the interface and concrete discount strategies to `thundermegazord.py`:**
   ```python
   from abc import ABC, abstractmethod


   class DiscountStrategy(ABC):
       """Contract for customer tier discount calculation."""

       @abstractmethod
       def calculate(self, amount: float) -> float:
           pass


   class VIPDiscount(DiscountStrategy):
       def calculate(self, amount: float) -> float:
           return amount * 0.85


   class PremiumDiscount(DiscountStrategy):
       def calculate(self, amount: float) -> float:
           return amount * 0.90


   class StandardDiscount(DiscountStrategy):
       def calculate(self, amount: float) -> float:
           return amount * 0.95
   ```

2. **Replace the `customer_type` conditionals inside `process_central_command`:**
   ```python
   discount_strategies: dict[str, DiscountStrategy] = {
       "vip": VIPDiscount(),
       "premium": PremiumDiscount(),
       "standard": StandardDiscount(),
   }
   discount_strategy = discount_strategies.get(customer_type, StandardDiscount())
   total_amount = discount_strategy.calculate(total_amount)
   ```

3. Run `pytest test_thundermegazord.py -v` again to confirm behavioral parity.

---

### Step 4: Applying the Open-Closed Principle (OCP) — Shipping

Apply the exact same **Strategy Pattern** to decouple regional shipping rules.

1. **Add the shipping contract and concrete strategies to `thundermegazord.py`:**
   ```python
   class ShippingStrategy(ABC):
       """Contract for regional shipping calculation."""

       @abstractmethod
       def calculate(self) -> float:
           pass


   class NorthShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 50.0


   class NortheastShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 40.0


   class SouthShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 30.0


   class DefaultShipping(ShippingStrategy):
       def calculate(self) -> float:
           return 20.0
   ```

2. **Replace the `region` conditionals inside `process_central_command`:**
   ```python
   shipping_strategies: dict[str, ShippingStrategy] = {
       "north": NorthShipping(),
       "northeast": NortheastShipping(),
       "south": SouthShipping(),
   }
   shipping_strategy = shipping_strategies.get(region, DefaultShipping())
   shipping = shipping_strategy.calculate()
   ```

---

### Step 5: Final Verification & Bonus Challenge (DIP)

1. Run the test suite and linter:
   ```bash
   pytest test_thundermegazord.py -v
   ruff check .
   ```

#### Expected Terminal Output:
```text
3 passed in 0.02s
All checks passed!
```

2. **Bonus Challenge (DIP — Dependency Inversion):** Notice that `ThunderMegazord` still instantiates `OrderRepository()` and `NotificationService()` directly inside `process_central_command`. Refactor `ThunderMegazord.__init__` to accept these dependencies via **Dependency Injection** with safe defaults (`repository: OrderRepository | None = None`, `notifier: NotificationService | None = None`), making it possible to swap in fakes/mocks during unit testing without modifying core business logic.
