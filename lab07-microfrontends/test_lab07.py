from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_api_v1_exists() -> None:
    """Verify internal catalog and inventory microservice endpoints."""
    catalog_resp = client.get("/api/v1/catalog")
    assert catalog_resp.status_code == 200
    assert len(catalog_resp.json()["products"]) == 2

    inventory_resp = client.get("/api/v1/inventory/1")
    assert inventory_resp.status_code == 200
    assert inventory_resp.json()["available"] is True


def test_bff_endpoint_exists() -> None:
    """Verify consolidated BFF showcase endpoint returns expected schema."""
    response = client.get("/api/bff/home")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["showcase"]) == 2
    assert "timestamp" in payload


def test_static_files_loading() -> None:
    """Verify HTML shell and decoupled Micro Frontend JS fragments load."""
    index_resp = client.get("/")
    assert index_resp.status_code == 200
    assert "/static/catalog.js" in index_resp.text
    assert "/static/cart.js" in index_resp.text

    catalog_js = client.get("/static/catalog.js")
    cart_js = client.get("/static/cart.js")
    assert catalog_js.status_code == 200
    assert cart_js.status_code == 200
    assert "renderCatalog" in catalog_js.text
    assert "updateCartUI" in cart_js.text
