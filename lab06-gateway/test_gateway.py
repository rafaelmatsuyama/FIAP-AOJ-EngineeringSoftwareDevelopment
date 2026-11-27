from fastapi.testclient import TestClient
from gateway import app

client = TestClient(app)


def test_users_me_endpoint_available() -> None:
    """Baseline contract: internal user service must respond with 200."""
    response = client.get("/users/me")
    assert response.status_code == 200
    assert response.json()["tier"] == "Premium"


def test_recent_orders_endpoint_available() -> None:
    """Baseline contract: internal orders service must respond with 200."""
    response = client.get("/orders/recent")
    assert response.status_code == 200
    assert len(response.json()["items"]) == 2


# --- MISSION TESTS (Fail until BFF and Rate Limit are implemented) ---


def test_mobile_home_success() -> None:
    """Mission 1: BFF /mobile-home must aggregate user and orders (200)."""
    response = client.get("/mobile-home")
    assert response.status_code == 200, (
        "ERROR: /mobile-home still returns 404 or an error."
    )

    data = response.json()
    assert "user" in data, "Missing user payload in BFF response"
    assert "orders" in data, "Missing orders payload in BFF response"
    assert len(data["orders"]) == 2


def test_rate_limit_blocking() -> None:
    """Mission 2: Rate limiter must block excessive /prices/list requests (429)."""
    status_codes = [client.get("/prices/list").status_code for _ in range(10)]

    assert 429 in status_codes, (
        f"ERROR: Gateway did not block the bot. Received: {status_codes}"
    )
