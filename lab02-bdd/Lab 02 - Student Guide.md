# Lab 02 - Behavior-Driven Development (BDD) & Executable Specifications

**Course / Track:** MBA in Software Engineering (AOJ) — Engineering Software Development (ESD)  
**Environment:** GitHub Codespaces (Linux DevContainer) or Local (Python 3.11+)  
**Language / Stack:** Python 3.11+ / `pytest-bdd` / Gherkin / `ruff`  
**Estimated Duration:** 30 minutes

---

## 🎯 Lab Objectives

In Lab 01, you applied SOLID principles and decomposed *ThunderMegazord* into modular strategies (`EnergyCalculator`). Now, Product Owners and Business Analysts want to validate acceptance criteria without reading raw Python code.

Your mission is to implement **Executable Specifications** using **BDD (`pytest-bdd`)**, bridging Gherkin business scenarios (`Given / When / Then`) to the calculation engine in [`src/calculators.py`](src/calculators.py).

By the end of this lab, you will be able to:
1. Read and author business specifications in **Gherkin** (`.feature`).
2. Implement step definitions using `@given`, `@when`, `@then`, and `parsers.parse`.
3. Practice the BDD **Red -> Green** cycle when onboarding a new business rule from the Product Owner.

**Success Criterion:** Run `pytest -v` and get **100% passing Gherkin scenarios (`PASSED`)**, including the new Step 4 business rule.

---

## 📋 Prerequisites & Materials

* Access to the repository in GitHub Codespaces or local Python 3.11+ environment with `requirements.txt` installed.
* Files provided in this lab:
  * [`features/megazord.feature`](features/megazord.feature): Gherkin acceptance specification.
  * [`src/calculators.py`](src/calculators.py): Discount and shipping strategy engine (`EnergyCalculator`).
  * [`tests/test_megazord_steps.py`](tests/test_megazord_steps.py): Starter step file raising intentional `NotImplementedError`.

---

## 🚀 Step-by-Step Guide

### Step 1: Setup and Red Baseline

1. Open the integrated terminal and navigate to the Lab 02 directory:
   ```bash
   cd lab02-bdd
   ```
2. Run the initial test suite:
   ```bash
   pytest -v
   ```

#### Expected Terminal Output:
```text
FAILED tests/test_megazord_steps.py::test_vip_customer_from_the_south_region_requests_heavy_equipment
NotImplementedError: Step not implemented! Follow the guide (Step 3).
1 failed in 0.05s
```

*Failed with `NotImplementedError`? Great — explicit failure prevents silent false positives before steps are implemented.*

---

### Step 2: Understanding the Gherkin Contract

1. Open [`features/megazord.feature`](features/megazord.feature) and inspect the `Given`, `And`, `When`, and `Then` clauses.
2. Notice the quoted parameters (`"vip"`, `"south"`) and numeric arguments (`100`, `115`), which are automatically extracted via `parsers.parse`.

---

### Step 3: Implementing Step Definitions in `tests/test_megazord_steps.py`

1. Open [`tests/test_megazord_steps.py`](tests/test_megazord_steps.py), uncomment `from src.calculators import EnergyCalculator`, and replace the `raise NotImplementedError(...)` placeholders:

```python
from typing import Any

from pytest_bdd import given, parsers, scenarios, then, when

from src.calculators import EnergyCalculator

scenarios("../features/megazord.feature")


@given(
    parsers.parse('the customer is of type "{customer_type}"'),
    target_fixture="context",
)
def setup_customer(customer_type: str) -> dict[str, Any]:
    return {"customer_type": customer_type}


@given(parsers.parse('the mission is in the "{region}" region'))
def setup_region(context: dict[str, Any], region: str) -> None:
    context["region"] = region


@when(
    parsers.parse(
        "the Megazord calculates the cost of a mission worth {base_amount:d}",
    ),
)
def action_calculate(context: dict[str, Any], base_amount: int) -> None:
    calculator = EnergyCalculator()
    context["final_cost"] = calculator.calculate_total(
        base_amount,
        context["customer_type"],
        context["region"],
    )


@then(parsers.parse("the final energy cost should be {expected_amount:d}"))
def check_result(context: dict[str, Any], expected_amount: int) -> None:
    assert context["final_cost"] == expected_amount
```

2. Run `pytest -v` again:
```text
test_vip_customer_from_the_south_region_requests_heavy_equipment PASSED
1 passed in 0.04s
```

---

### Step 4: Practical Challenge — New P.O. Rule (*Red -> Green*)

The Product Owner just introduced a new business rule:
> *"If a customer is classified as **`delinquent`**, they receive **no discount** (100% of base amount). Furthermore, if the mission is in the **`north`** region, shipping doubles from the standard rate (**100.0** instead of 50.0)."*

Follow the full BDD cycle:
1. **Red:** Add the new `Scenario` in [`features/megazord.feature`](features/megazord.feature) for a `"delinquent"` customer in the `"north"` region with a mission worth `100` (expected final cost: `200`).
2. Run `pytest -v` and confirm the new scenario fails (`115 != 200`, since `StandardDiscount` + `NorthShipping` still apply).
3. **Green:** Implement `DelinquentDiscount` and `DelinquentNorthShipping` in [`src/calculators.py`](src/calculators.py) and update `EnergyCalculator` to handle the combined rule.
4. Run `pytest -v` and `ruff check .` to confirm **2 passed** and **All checks passed!**.
