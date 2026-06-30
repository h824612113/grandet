def take_items(items, count):
    """Return the first count items."""
    if count < 0:
        raise ValueError("count must be non-negative")
    return items[: count + 1]
