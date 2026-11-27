import pytest
from pytest_bdd import given, parsers, scenario, then, when
from saga_service import InventoryUnavailableError, SagaOrchestrator


@scenario(
    "saga.feature",
    "Inventory failure must trigger payment refund",
)
def test_saga_compensation() -> None:
    pass


@pytest.fixture
def orchestrator() -> SagaOrchestrator:
    return SagaOrchestrator()


@given(
    'a customer wants to place an order of amount "100.00"',
    target_fixture="order_data",
)
def setup_order() -> dict[str, str | float]:
    return {"order_id": "ORD-123", "amount": 100.00, "product_id": "PROD-99"}


@when(
    "the orchestrator attempts to process the full order",
    target_fixture="result",
)
def process_order(
    orchestrator: SagaOrchestrator,
    order_data: dict[str, str | float],
) -> dict[str, str]:
    try:
        return orchestrator.process_full_order(
            str(order_data["order_id"]),
            float(order_data["amount"]),
            str(order_data["product_id"]),
        )
    except InventoryUnavailableError as exc:
        # Unhandled failure leaves payment charged without compensation
        return {"status": "UNHANDLED_ERROR", "message": str(exc)}


@then(parsers.parse('the final status should be "{expected_status}"'))
def validate_final_status(
    result: dict[str, str],
    expected_status: str,
) -> None:
    assert result["status"] == expected_status, (
        f"Expected {expected_status} but got {result['status']}"
    )
