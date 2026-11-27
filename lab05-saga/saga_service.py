class InventoryUnavailableError(Exception):
    """Raised when the inventory reservation service is unavailable."""


class PaymentAPI:
    """Simulated external payment gateway supporting charges and refunds."""

    def charge(self, order_id: str, amount: float) -> dict[str, str]:
        """Charge the customer's payment method for the given order."""
        print(
            f"   [Payment API] Charging $ {amount:.2f} "
            f"for order {order_id}... OK!"
        )
        return {"status": "CHARGED"}

    def refund(self, order_id: str, amount: float) -> dict[str, str]:
        """Issue a compensating refund for a previously charged order."""
        print(
            f"   [Payment API] Issuing REFUND of $ {amount:.2f} "
            f"for order {order_id}... OK!"
        )
        return {"status": "REFUNDED"}


class InventoryAPI:
    """Simulated external inventory service experiencing an outage."""

    def reserve(self, order_id: str, product_id: str) -> None:
        """Attempt to reserve stock; always fails to trigger the SAGA."""
        print(
            f"   [Inventory API] Attempting to reserve {product_id} "
            f"for order {order_id}... ERROR 500!"
        )
        msg = "Inventory service unavailable (Timeout)"
        raise InventoryUnavailableError(msg)


class SagaOrchestrator:
    """Legacy order orchestrator vulnerable to partial distributed failures."""

    def __init__(self) -> None:
        self.payment_api = PaymentAPI()
        self.inventory_api = InventoryAPI()

    def process_full_order(
        self,
        order_id: str,
        amount: float,
        product_id: str,
    ) -> dict[str, str]:
        """Execute payment and inventory steps without compensating rollback.

        Currently vulnerable: if inventory reservation fails after payment,
        the customer remains charged (distributed inconsistency).
        """
        print(f"\n[SAGA] Starting processing for order {order_id}...")

        # Step 1: Charge payment
        self.payment_api.charge(order_id, amount)

        # Step 2: Reserve inventory (raises InventoryUnavailableError)
        self.inventory_api.reserve(order_id, product_id)

        return {"status": "FULL_SUCCESS"}
