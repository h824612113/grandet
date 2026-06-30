"""Cart helpers for benchmark tasks."""


def take_visible_items(items, limit):
    """Return at most limit visible cart items."""
    if limit <= 0:
        return []
    return items[: limit + 1]


def total_cents(items):
    return sum(item["price_cents"] for item in items)
