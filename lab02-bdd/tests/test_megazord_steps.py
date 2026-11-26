from typing import Any

from pytest_bdd import given, parsers, scenarios, then, when

# Uncomment in Step 3 when wiring the action step:
# from src.calculators import EnergyCalculator

# Point pytest-bdd to the Gherkin specification file
scenarios("../features/megazord.feature")


# GIVEN: Initial test state setup
@given(
    parsers.parse('the customer is of type "{customer_type}"'),
    target_fixture="context",
)
def setup_customer(customer_type: str) -> dict[str, Any]:
    """Store customer tier inside the shared scenario context."""
    raise NotImplementedError("Step not implemented! Follow the guide (Step 3).")


@given(parsers.parse('the mission is in the "{region}" region'))
def setup_region(context: dict[str, Any], region: str) -> None:
    """Attach mission region to the scenario context."""
    raise NotImplementedError("Step not implemented! Follow the guide (Step 3).")


# WHEN: System action under test
@when(
    parsers.parse(
        "the Megazord calculates the cost of a mission worth {base_amount:d}",
    ),
)
def action_calculate(context: dict[str, Any], base_amount: int) -> None:
    """Invoke EnergyCalculator and store final_cost in context."""
    raise NotImplementedError("Step not implemented! Follow the guide (Step 3).")


# THEN: Behavioral assertion
@then(parsers.parse("the final energy cost should be {expected_amount:d}"))
def check_result(context: dict[str, Any], expected_amount: int) -> None:
    """Assert that computed final_cost matches expected_amount."""
    raise NotImplementedError("Step not implemented! Follow the guide (Step 3).")
