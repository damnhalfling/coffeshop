"""Pricing service for the Coffee Shop Order Management API.

Provides pure price calculation logic isolated from side effects,
using Decimal arithmetic throughout for precision.
"""

from decimal import Decimal

from app.catalog.data import CATALOG
from app.errors import CatalogError
from app.models.domain import Product
from app.models.requests import OrderItemRequest


class PricingService:
    """Pure price calculation logic, isolated from side effects."""

    def __init__(self, catalog: list[Product] = CATALOG) -> None:
        self._catalog = catalog

    def calculate_item_price(self, product_name: str, variation_name: str) -> Decimal:
        """Calculate the price for a single item (base_price + price_change).

        Args:
            product_name: Name of the product from the catalog.
            variation_name: Name of the variation for the product.

        Returns:
            The computed price as a Decimal.

        Raises:
            CatalogError: If the product or variation is not found in the catalog.
        """
        # Look up the product by name
        product = next(
            (p for p in self._catalog if p.name == product_name),
            None,
        )
        if product is None:
            raise CatalogError(f"Product '{product_name}' not found in catalog")

        # Look up the variation by name within the product
        variation = next(
            (v for v in product.variations if v.name == variation_name),
            None,
        )
        if variation is None:
            raise CatalogError(
                f"Variation '{variation_name}' not found for product '{product_name}'"
            )

        return product.base_price + variation.price_change

    def calculate_order_total(self, items: list[OrderItemRequest]) -> Decimal:
        """Calculate the total price for a list of order items.

        Args:
            items: List of order item requests with product and variation names.

        Returns:
            The total order price as a Decimal.

        Raises:
            CatalogError: If any item references an invalid product or variation.
        """
        return sum(
            (self.calculate_item_price(item.product, item.variation) for item in items),
            Decimal("0"),
        )
