"""Unit tests for the PricingService."""

from decimal import Decimal

import pytest

from app.errors import CatalogError
from app.models.domain import Product, Variation
from app.models.requests import OrderItemRequest
from app.services.pricing_service import PricingService


@pytest.fixture
def catalog() -> list[Product]:
    """A small test catalog."""
    return [
        Product(
            name="Latte",
            base_price=Decimal("4.00"),
            variations=[
                Variation(name="Pumpkin Spice", price_change=Decimal("0.50")),
                Variation(name="Vanilla", price_change=Decimal("0.30")),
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
    ]


@pytest.fixture
def pricing_service(catalog: list[Product]) -> PricingService:
    """PricingService initialized with the test catalog."""
    return PricingService(catalog=catalog)


class TestCalculateItemPrice:
    """Tests for calculate_item_price."""

    def test_returns_base_plus_price_change(self, pricing_service: PricingService) -> None:
        price = pricing_service.calculate_item_price("Latte", "Pumpkin Spice")
        assert price == Decimal("4.50")

    def test_zero_price_change(self, pricing_service: PricingService) -> None:
        price = pricing_service.calculate_item_price("Espresso", "Single Shot")
        assert price == Decimal("2.50")

    def test_raises_catalog_error_for_invalid_product(
        self, pricing_service: PricingService
    ) -> None:
        with pytest.raises(CatalogError, match="Product 'NonExistent' not found"):
            pricing_service.calculate_item_price("NonExistent", "Vanilla")

    def test_raises_catalog_error_for_invalid_variation(
        self, pricing_service: PricingService
    ) -> None:
        with pytest.raises(CatalogError, match="Variation 'Caramel' not found for product 'Latte'"):
            pricing_service.calculate_item_price("Latte", "Caramel")

    def test_result_is_decimal(self, pricing_service: PricingService) -> None:
        price = pricing_service.calculate_item_price("Espresso", "Double Shot")
        assert isinstance(price, Decimal)
        assert price == Decimal("3.50")


class TestCalculateOrderTotal:
    """Tests for calculate_order_total."""

    def test_single_item_total(self, pricing_service: PricingService) -> None:
        items = [OrderItemRequest(product="Latte", variation="Vanilla")]
        total = pricing_service.calculate_order_total(items)
        assert total == Decimal("4.30")

    def test_multiple_items_total(self, pricing_service: PricingService) -> None:
        items = [
            OrderItemRequest(product="Latte", variation="Pumpkin Spice"),
            OrderItemRequest(product="Espresso", variation="Double Shot"),
        ]
        total = pricing_service.calculate_order_total(items)
        assert total == Decimal("8.00")

    def test_empty_items_returns_zero(self, pricing_service: PricingService) -> None:
        total = pricing_service.calculate_order_total([])
        assert total == Decimal("0")

    def test_raises_catalog_error_for_invalid_item(
        self, pricing_service: PricingService
    ) -> None:
        items = [OrderItemRequest(product="BadProduct", variation="BadVariation")]
        with pytest.raises(CatalogError):
            pricing_service.calculate_order_total(items)

    def test_result_is_decimal(self, pricing_service: PricingService) -> None:
        items = [OrderItemRequest(product="Latte", variation="Vanilla")]
        total = pricing_service.calculate_order_total(items)
        assert isinstance(total, Decimal)
