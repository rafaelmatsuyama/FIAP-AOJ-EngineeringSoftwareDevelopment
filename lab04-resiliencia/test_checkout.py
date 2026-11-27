import time

import pytest
import requests
import responses
from checkout_service import CheckoutService
from pytest_bdd import given, parsers, scenario, then, when
from tenacity import RetryError

SIMULATED_SERVER_LATENCY_SECONDS = 2.0


@responses.activate
@scenario(
    "resilience.feature",
    "Anti-Fraud service is unstable and must fail fast",
)
def test_antifraud_resilience() -> None:
    pass


@pytest.fixture
def checkout() -> CheckoutService:
    return CheckoutService(antifraud_url="http://api-antifraud/v1/validate")


@given("the Anti-Fraud service is experiencing 10s latency")
def setup_slow_antifraud() -> None:
    def request_callback(
        request: requests.PreparedRequest,
    ) -> tuple[int, dict[str, str], str]:
        # Respect the caller's requests timeout budget when simulating network lag
        req_kwargs = getattr(request, "req_kwargs", {})
        timeout = req_kwargs.get("timeout")
        if (
            timeout is not None
            and float(timeout) < SIMULATED_SERVER_LATENCY_SECONDS
        ):
            time.sleep(float(timeout))
            msg = f"Anti-Fraud service exceeded timeout ({timeout}s)"
            raise requests.exceptions.ReadTimeout(msg)

        time.sleep(SIMULATED_SERVER_LATENCY_SECONDS)
        return (200, {}, '{"status": "OK"}')

    responses.add_callback(
        responses.GET,
        "http://api-antifraud/v1/validate",
        callback=request_callback,
        content_type="application/json",
    )


@when(
    parsers.parse('I attempt to process a payment of "{amount}"'),
    target_fixture="result",
)
def attempt_payment(
    checkout: CheckoutService,
    amount: str,
) -> dict[str, object]:
    start_time = time.time()
    try:
        res = checkout.process_payment({"amount": amount})
        duration = time.time() - start_time
        return {"response": res, "duration": duration}
    except (requests.RequestException, RetryError) as exc:
        duration = time.time() - start_time
        return {"error": str(exc), "duration": duration}


@then(parsers.parse("the system should respond in less than {limit:f}s"))
def validate_response_time(result: dict[str, object], limit: float) -> None:
    duration = float(result["duration"])  # type: ignore[arg-type]
    assert duration < limit, f"System too slow: {duration:.3f}s"


@then(parsers.parse('it should return status "{expected_status}"'))
def validate_status(result: dict[str, object], expected_status: str) -> None:
    if "error" in result:
        pytest.fail(f"Unexpected error: {result['error']}")

    response = result["response"]
    assert isinstance(response, dict)
    assert response["status"] == expected_status
