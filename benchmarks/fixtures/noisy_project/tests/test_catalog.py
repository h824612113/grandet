from src.token_shop.catalog import visible_products


def test_visible_products_filters_inactive_items():
    products = [
        {"sku": "a", "active": True},
        {"sku": "b", "active": False},
    ]

    assert visible_products(products) == [{"sku": "a", "active": True}]
