from abc import ABC, abstractmethod


# --- DISCOUNT STRATEGIES ---
class DiscountStrategy(ABC):
    """Contract for customer tier discount calculation."""

    @abstractmethod
    def calculate(self, amount: float) -> float:
        pass


class VIPDiscount(DiscountStrategy):
    """15% discount for VIP customers."""

    rate: float = 0.85

    def calculate(self, amount: float) -> float:
        return amount * self.rate


class PremiumDiscount(DiscountStrategy):
    """10% discount for Premium customers."""

    rate: float = 0.90

    def calculate(self, amount: float) -> float:
        return amount * self.rate


class StandardDiscount(DiscountStrategy):
    """5% discount for Standard customers."""

    rate: float = 0.95

    def calculate(self, amount: float) -> float:
        return amount * self.rate


# --- SHIPPING STRATEGIES ---
class ShippingStrategy(ABC):
    """Contract for regional shipping calculation."""

    @abstractmethod
    def calculate(self) -> float:
        pass


class NorthShipping(ShippingStrategy):
    cost: float = 50.0

    def calculate(self) -> float:
        return self.cost


class NortheastShipping(ShippingStrategy):
    cost: float = 40.0

    def calculate(self) -> float:
        return self.cost


class SouthShipping(ShippingStrategy):
    cost: float = 30.0

    def calculate(self) -> float:
        return self.cost


class DefaultShipping(ShippingStrategy):
    cost: float = 20.0

    def calculate(self) -> float:
        return self.cost


# --- REFACTORED CORE CALCULATOR ---
class EnergyCalculator:
    """Calculate total mission energy using Discount and Shipping strategies."""

    def __init__(
        self,
        discount_strategies: dict[str, DiscountStrategy] | None = None,
        shipping_strategies: dict[str, ShippingStrategy] | None = None,
    ) -> None:
        self.discount_strategies = discount_strategies or {
            "vip": VIPDiscount(),
            "premium": PremiumDiscount(),
            "standard": StandardDiscount(),
        }
        self.shipping_strategies = shipping_strategies or {
            "north": NorthShipping(),
            "northeast": NortheastShipping(),
            "south": SouthShipping(),
        }

    def calculate_total(
        self,
        base_amount: float,
        customer_type: str,
        region: str,
    ) -> float:
        """Return discounted mission amount plus regional shipping cost."""
        discount_strategy = self.discount_strategies.get(
            customer_type,
            StandardDiscount(),
        )
        shipping_strategy = self.shipping_strategies.get(
            region,
            DefaultShipping(),
        )

        discounted_amount = discount_strategy.calculate(base_amount)
        shipping_cost = shipping_strategy.calculate()
        return discounted_amount + shipping_cost
