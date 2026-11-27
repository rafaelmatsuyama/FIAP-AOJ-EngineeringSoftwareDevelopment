class InventoryItem:
    """Anemic domain entity representing an item in a player's inventory."""

    def __init__(self, name: str, price: float) -> None:
        self.name = name
        self.price = price


class Inventory:
    """Anemic container holding inventory items without domain behavior."""

    def __init__(self) -> None:
        self.items: list[InventoryItem] = []


class TavernkeeperService:
    """Legacy service violating GRASP Information Expert and Creator."""

    def sell_potion(self, inventory: Inventory) -> None:
        """Sell a healing potion and push it directly into the inventory."""
        print("Tavernkeeper: 'Here is your potion, traveler!'")
        # CREATOR VIOLATION: Service instantiates InventoryItem directly.
        new_item = InventoryItem("Potion of Healing", 50.0)
        inventory.items.append(new_item)

    def sell_sword(self, inventory: Inventory) -> None:
        """Sell a longsword and push it directly into the inventory."""
        print("Tavernkeeper: 'This is a razor-sharp blade!'")
        new_item = InventoryItem("Longsword", 150.0)
        inventory.items.append(new_item)

    def calculate_backpack_total(self, inventory: Inventory) -> float:
        """Compute total inventory value from outside the domain class."""
        # INFORMATION EXPERT VIOLATION: Service reads another object's list.
        total = 0.0
        for item in inventory.items:
            total += item.price
        return total


if __name__ == "__main__":
    backpack = Inventory()
    service = TavernkeeperService()

    service.sell_potion(backpack)
    service.sell_sword(backpack)

    total_value = service.calculate_backpack_total(backpack)
    print(f"Total amount due: {total_value} gold pieces.")
