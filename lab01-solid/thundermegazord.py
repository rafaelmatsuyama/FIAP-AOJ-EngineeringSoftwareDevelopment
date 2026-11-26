import uuid
from typing import Any


class ThunderMegazord:
    """THUNDER MEGAZORD: Legacy God Class mixing domain, policies, and I/O.

    Your mission is to dismantle this Megazord into smaller, specialized
    components following SOLID principles:
    - SRP: Validates, computes discounts/shipping, persists, and notifies.
    - OCP: Adding new discounts or regions requires editing core branches.
    - DIP: Tightly coupled to concrete console I/O and logging primitives.
    """

    def __init__(self, unit_name: str = "MEGAZORD") -> None:
        self.unit_name = unit_name

    def process_central_command(self, order_data: dict[str, Any]) -> bool:
        """Process an incoming mission order end to end."""
        print(f"--- STARTING {self.unit_name} PROTOCOL ---")

        # 1. Validation sensors
        if not order_data.get("items"):
            print("[ALERT] System out of ammo (order without items)")
            return False

        # 2. Discount core (OCP violation)
        total_amount = float(order_data.get("total_amount", 0.0))
        customer_type = order_data.get("customer_type", "standard")

        if customer_type == "vip":
            total_amount *= 0.85
        elif customer_type == "premium":
            total_amount *= 0.90
        else:
            total_amount *= 0.95

        # 3. Shipping thrusters (OCP violation)
        region = order_data.get("region", "southeast")
        if region == "north":
            shipping = 50.0
        elif region == "northeast":
            shipping = 40.0
        elif region == "south":
            shipping = 30.0
        else:
            shipping = 20.0

        final_amount = total_amount + shipping

        # 4. Persistence crystal (SRP/DIP violation)
        order_id = str(uuid.uuid4())[:8]
        print(f"[LOG] Saving data to memory crystal {order_id}...")
        print(f"[STATUS] Final Energy Required: $ {final_amount:.2f}")

        # 5. Intergalactic communication (SRP/DIP violation)
        email = order_data.get("email")
        if email:
            print(f"[SIGNAL] Sending telemetry to {email}...")

        print(f"--- {self.unit_name} OPERATION COMPLETED ---")
        return True


if __name__ == "__main__":
    megazord = ThunderMegazord()
    sample_order = {
        "items": ["Thunder Sword", "Power Shield"],
        "total_amount": 5000.0,
        "customer_type": "vip",
        "region": "north",
        "email": "zordon@commandcenter.io",
    }
    megazord.process_central_command(sample_order)
