"""Old cart helpers kept for migration reference."""


def take_visible_items(items, limit):
    if limit <= 0:
        return []
    return items[:limit]
