import time
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="ESD Micro Frontends & BFF Lab")


# Internal microservice mocks
@app.get("/api/v1/catalog")
async def get_catalog() -> dict[str, list[dict[str, int | str | float]]]:
    """Return the product catalog from the catalog microservice."""
    return {
        "products": [
            {"id": 1, "name": "Lightsaber", "price": 1500.0},
            {"id": 2, "name": "Invisibility Cloak", "price": 3000.0},
        ]
    }


@app.get("/api/v1/inventory/{product_id}")
async def get_inventory(product_id: int) -> dict[str, int | bool | str]:
    """Return stock availability for a given product ID."""
    return {"id": product_id, "available": True, "delivery": "2 days"}


# --- BFF ENDPOINT: Consolidated catalog + stock for the frontend ---
@app.get("/api/bff/home")
async def bff_home() -> dict[str, object]:
    """Aggregate catalog and stock status into a single showcase payload."""
    return {
        "showcase": [
            {
                "id": 1,
                "name": "Lightsaber",
                "price": 1500.0,
                "stock": "Available",
            },
            {
                "id": 2,
                "name": "Invisibility Cloak",
                "price": 3000.0,
                "stock": "Available",
            },
        ],
        "timestamp": time.time(),
    }


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def read_index() -> FileResponse:
    """Serve the Micro Frontends shell HTML page."""
    return FileResponse(STATIC_DIR / "index.html")
