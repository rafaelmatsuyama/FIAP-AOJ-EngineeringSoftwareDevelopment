from fastapi import FastAPI

app = FastAPI(title="ESD API Gateway & BFF Lab")


# Internal microservice mocks (simulating backend services)
@app.get("/users/me")
async def get_user() -> dict[str, int | str]:
    """Return the authenticated user's profile."""
    return {"id": 1, "name": "Rafael Matsuyama", "tier": "Premium"}


@app.get("/orders/recent")
async def get_recent_orders() -> dict[str, list[dict[str, int | float]]]:
    """Return the user's most recent orders."""
    return {
        "items": [
            {"id": 101, "total": 50.0},
            {"id": 102, "total": 120.0},
        ]
    }


# --- LAB 06: VULNERABLE ENDPOINT (BOT TARGET) ---
@app.get("/prices/list")
async def list_prices() -> dict[str, list[float] | str]:
    """Return catalog prices without rate limiting (vulnerable to bots)."""
    return {"prices": [10.0, 20.0, 30.0], "status": "unprotected"}


# --- LAB 06: BFF MISSION ---
# Implement GET /mobile-home aggregating /users/me and /orders/recent.
