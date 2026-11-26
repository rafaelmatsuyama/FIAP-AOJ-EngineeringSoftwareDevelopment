from thundermegazord import ThunderMegazord


def test_order_processing_success() -> None:
    megazord = ThunderMegazord()
    order = {
        "items": ["Item 1"],
        "total_amount": 100.0,
        "customer_type": "vip",
        "region": "south",
        "email": "test@example.com",
    }
    assert megazord.process_central_command(order) is True


def test_order_processing_fails_without_items() -> None:
    megazord = ThunderMegazord()
    order = {
        "items": [],
        "total_amount": 100.0,
        "customer_type": "vip",
        "region": "south",
        "email": "test@example.com",
    }
    assert megazord.process_central_command(order) is False


def test_vip_south_order_calculation(capsys) -> None:
    # VIP: 15% discount (100 -> 85) + South shipping: 30 (85 + 30 = 115.00)
    megazord = ThunderMegazord()
    order = {
        "items": ["Item 1"],
        "total_amount": 100.0,
        "customer_type": "vip",
        "region": "south",
    }
    result = megazord.process_central_command(order)
    captured = capsys.readouterr()

    assert result is True
    assert "$ 115.00" in captured.out
