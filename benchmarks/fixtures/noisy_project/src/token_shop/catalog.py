"""Catalog helpers unrelated to the failing cart test."""


def visible_products(products):
    return [product for product in products if product.get("active", True)]
