from tavern import Inventory, InventoryItem, TavernkeeperService


def test_basic_item_sale() -> None:
    backpack = Inventory()
    service = TavernkeeperService()

    service.sell_sword(backpack)
    backpack.items.append(InventoryItem("Iron Shield", 50.0))

    # Validate that both non-magical items are in the inventory
    assert len(backpack.items) == 2

    # Validate base total calculation without magic item tax
    total = service.calculate_backpack_total(backpack)
    assert total == 200.0  # 150.0 Longsword + 50.0 Iron Shield


def test_magic_tax_final_challenge() -> None:
    backpack = Inventory()
    service = TavernkeeperService()

    service.sell_potion(backpack)  # 50.0 + 10% = 55.0
    service.sell_sword(backpack)  # 150.0 (no tax)

    # Expected total is 205.0 gold pieces; legacy code lacks the magic tax.
    total = service.calculate_backpack_total(backpack)
    assert total == 205.0, (
        "Magic Tax challenge (10% on potions) has not been implemented yet!"
    )
