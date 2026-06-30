from src.token_shop.cart import take_visible_items


def test_take_visible_items_respects_limit():
    items = ["alpha", "beta", "gamma", "delta"]

    assert take_visible_items(items, 2) == ["alpha", "beta"]


def test_take_visible_items_handles_zero_limit():
    assert take_visible_items(["alpha"], 0) == []
