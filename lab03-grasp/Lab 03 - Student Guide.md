# Lab 03 - GRASP Principles: Information Expert & Creator (The Anemic Tavern)

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / `pytest` / `ruff` / GRASP  
**Estimated Duration:** 30 minutes

---

## 🎯 Lab Objectives

In this laboratory, you will refactor an RPG Tavern module in [`tavern.py`](tavern.py) that currently suffers from the **Anemic Domain Model** anti-pattern:

* Domain classes (`InventoryItem` and `Inventory`) act merely as passive data bags with no behavior.
* All creation and valuation logic is crammed into `TavernkeeperService`, which reaches into `Inventory.items` to sum prices and instantiate items externally.

By the end of this lab, you will be able to:
1. Identify the **Anemic Domain Model** anti-pattern in object-oriented Python code.
2. Apply **Information Expert** by moving calculation logic into the class that owns the required data.
3. Apply **Creator** by delegating `InventoryItem` instantiation to `Inventory`.
4. Implement an isolated domain tax rule and verify both behavior and code hygiene using **`pytest`** and **`ruff`**.

**Success Criterion:** Run `pytest test_tavern.py -v` and achieve **100% passing tests (2 passed)** after completing the refactorings and final challenge.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`tavern.py`](tavern.py): Legacy anemic domain module with intentional GRASP violations.
  * [`test_tavern.py`](test_tavern.py): Regression suite with a green baseline test and a failing (*Red*) challenge test.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup, Diagnosis, and Red-Green Baseline

1. Open the integrated terminal (`Ctrl + ~` or `Ctrl + J`) and navigate to the Lab 03 folder:
   ```bash
   cd lab03-grasp
   ```
2. Inspect [`tavern.py`](tavern.py) and locate the two structural issues:
   * `Inventory` stores `self.items`, yet exposes zero business methods.
   * `TavernkeeperService` instantiates `InventoryItem` directly and loops over `inventory.items` to compute the total.
3. Run the initial test suite before editing any code:
   ```bash
   pytest test_tavern.py -v
   ```

#### Expected Terminal Output:
```text
test_tavern.py::test_basic_item_sale PASSED
test_tavern.py::test_magic_tax_final_challenge FAILED

1 failed, 1 passed in 0.03s
```

*`test_basic_item_sale` passes while `test_magic_tax_final_challenge` fails intentionally. Never refactor without a safety net!*

---

### Step 2: Applying *Information Expert*

The **Information Expert** principle states that the responsibility for computing a result belongs to the class holding the data required to compute it. Because `Inventory` owns `self.items`, it is the natural expert for calculating the total value.

1. **Add `calculate_total_value` to `Inventory` in `tavern.py`:**
   ```python
   class Inventory:
       """Domain container managing inventory items and valuation."""

       def __init__(self) -> None:
           self.items: list[InventoryItem] = []

       def calculate_total_value(self) -> float:
           """Return the sum of all item prices in the inventory."""
           return sum(item.price for item in self.items)
   ```

2. **Delegate the calculation inside `TavernkeeperService.calculate_backpack_total`:**
   ```python
   def calculate_backpack_total(self, inventory: Inventory) -> float:
       """Delegate total calculation to the Inventory expert."""
       return inventory.calculate_total_value()
   ```

3. Run `pytest test_tavern.py -v` and confirm `test_basic_item_sale` stays green.

---

### Step 3: Applying *Creator*

The **Creator** principle states that if class `B` aggregates or contains instances of `A`, then `B` should be responsible for creating `A`. Since `Inventory` holds `InventoryItem` instances, `TavernkeeperService` should not instantiate `InventoryItem` directly.

1. **Add `add_new_item` to `Inventory` in `tavern.py`:**
   ```python
   def add_new_item(self, name: str, price: float) -> InventoryItem:
       """Create and store a new item inside the inventory."""
       new_item = InventoryItem(name, price)
       self.items.append(new_item)
       return new_item
   ```

2. **Simplify `sell_potion` and `sell_sword` in `TavernkeeperService`:**
   ```python
   def sell_potion(self, inventory: Inventory) -> None:
       """Sell a healing potion using Inventory as Creator."""
       print("Tavernkeeper: 'Here is your potion, traveler!'")
       inventory.add_new_item("Potion of Healing", 50.0)

   def sell_sword(self, inventory: Inventory) -> None:
       """Sell a longsword using Inventory as Creator."""
       print("Tavernkeeper: 'This is a razor-sharp blade!'")
       inventory.add_new_item("Longsword", 150.0)
   ```

3. Run `pytest test_tavern.py -v` again to confirm `test_basic_item_sale` still passes.

---

### Step 4: Practical Challenge (The Magic Tax) & Final Verification

The King has enacted a new Guild tax across the Tavern:

> **Business Rule:** Every magic item purchased must incur an additional **10% tax** when computing the inventory total (`item.price * 1.10`). Magic items are defined as any item whose name starts with `"Potion"` (e.g., `"Potion of Healing"`).

1. **Update `Inventory.calculate_total_value` in `tavern.py`:**
   * Implement the Magic Tax rule inside the domain (`Inventory`) without modifying a single line of `TavernkeeperService`.
   * Tip: extract constants instead of hardcoding magic literals in the calculation.
2. **Run the full test and linter verification:**
   ```bash
   pytest test_tavern.py -v
   ruff check .
   ```

#### Expected Terminal Output:
```text
test_tavern.py::test_basic_item_sale PASSED
test_tavern.py::test_magic_tax_final_challenge PASSED

2 passed in 0.03s
All checks passed!
```

3. **Reflection Challenge (Architecture):** Notice that adding `if item.name.startswith("Potion")` inside `Inventory.calculate_total_value` introduces a hardcoded conditional. How could you evolve this rule using **GRASP Polymorphism** or the **Strategy Pattern** (from Lab 01) so new tax categories (e.g., enchanted weapons, scrolls) can be added without modifying `Inventory`?
