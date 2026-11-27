import requests

DEFAULT_ANTIFRAUD_URL = "http://localhost:8080/v1/validate"
LEGACY_TIMEOUT_SECONDS = 30


class CheckoutService:
    """Legacy checkout service vulnerable to cascading latency failures."""

    def __init__(self, antifraud_url: str = DEFAULT_ANTIFRAUD_URL) -> None:
        self.antifraud_url = antifraud_url

    def process_payment(
        self,
        transaction: dict[str, str | float],
    ) -> dict[str, str | int]:
        """Process a payment by calling the external Anti-Fraud API.

        Currently vulnerable: uses a 30s timeout without retry or fallback,
        which blocks caller threads under downstream latency spikes.
        """
        _ = transaction
        try:
            response = requests.get(
                self.antifraud_url,
                timeout=LEGACY_TIMEOUT_SECONDS,
            )
            return response.json()
        except requests.RequestException as exc:
            print(f"Transaction error: {exc}")
            raise
