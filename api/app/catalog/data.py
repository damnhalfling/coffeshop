"""Static product catalog for the Coffee Shop Order Management API."""

from decimal import Decimal

from app.models.domain import Product, Variation

CATALOG: list[Product] = [
    Product(
        name="Latte",
        base_price=Decimal("4.00"),
        variations=[
            Variation(name="Pumpkin Spice", price_change=Decimal("0.50")),
            Variation(name="Vanilla", price_change=Decimal("0.30")),
            Variation(name="Hazelnut", price_change=Decimal("0.40")),
        ],
    ),
    Product(
        name="Espresso",
        base_price=Decimal("2.50"),
        variations=[
            Variation(name="Single Shot", price_change=Decimal("0.00")),
            Variation(name="Double Shot", price_change=Decimal("1.00")),
        ],
    ),
    Product(
        name="Macchiato",
        base_price=Decimal("4.00"),
        variations=[
            Variation(name="Caramel", price_change=Decimal("0.50")),
            Variation(name="Vanilla", price_change=Decimal("0.30")),
        ],
    ),
    Product(
        name="Iced Coffee",
        base_price=Decimal("3.50"),
        variations=[
            Variation(name="Regular", price_change=Decimal("0.00")),
            Variation(name="Sweetened", price_change=Decimal("0.30")),
            Variation(name="Extra Ice", price_change=Decimal("0.20")),
        ],
    ),
    Product(
        name="Donuts",
        base_price=Decimal("2.00"),
        variations=[
            Variation(name="Glazed", price_change=Decimal("0.00")),
            Variation(name="Jelly", price_change=Decimal("0.30")),
            Variation(name="Boston Cream", price_change=Decimal("0.50")),
        ],
    ),
]
