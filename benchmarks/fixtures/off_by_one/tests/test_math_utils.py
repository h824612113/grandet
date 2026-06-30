from math_utils import take_items


def test_take_items_returns_exact_count():
    assert take_items(["a", "b", "c"], 2) == ["a", "b"]


def test_take_items_allows_zero():
    assert take_items(["a", "b"], 0) == []
