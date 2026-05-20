"""Unit tests for the MenuService."""

from decimal import Decimal

from app.models.domain import Product, Variation
from app.models.responses import MenuProductResponse, VariationResponse
from app.services.menu_service import MenuService


class TestMenuService:
    """Tests for MenuService.get_menu()."""

    def test_get_menu_returns_all_products(self) -> None:
        """get_menu returns one MenuProductResponse per product in catalog."""
        catalog = [
            Product(
                name="Latte",
                base_price=Decimal("4.00"),
                variations=[
                    Variation(name="Vanilla", price_change=Decimal("0.30")),
                ],
            ),
            Product(
                name="Espresso",
                base_price=Decimal("2.50"),
                variations=[
                    Variation(name="Double Shot", price_change=Decimal("1.00")),
                ],
            ),
        ]
        service = MenuService(catalog=catalog)
        result = service.get_menu()

        assert len(result) == 2
        assert all(isinstance(item, MenuProductResponse) for item in result)

    def test_get_menu_maps_product_fields_correctly(self) -> None:
        """Each product maps name to product, base_price to float."""
        catalog = [
            Product(
                name="Macchiato",
                base_price=Decimal("4.00"),
                variations=[
                    Variation(name="Caramel", price_change=Decimal("0.50")),
                ],
            ),
        ]
        service = MenuService(catalog=catalog)
        result = service.get_menu()

        assert result[0].product == "Macchiato"
        assert result[0].base_price == 4.0

    def test_get_menu_maps_variations_correctly(self) -> None:
        """Variations are converted to VariationResponse with float price_change."""
        catalog = [
            Product(
                name="Latte",
                base_price=Decimal("4.00"),
                variations=[
                    Variation(name="Pumpkin Spice", price_change=Decimal("0.50")),
                    Variation(name="Vanilla", price_change=Decimal("0.30")),
                ],
            ),
        ]
        service = MenuService(catalog=catalog)
        result = service.get_menu()

        variations = result[0].variations
        assert len(variations) == 2
        assert variations[0] == VariationResponse(name="Pumpkin Spice", price_change=0.5)
        assert variations[1] == VariationResponse(name="Vanilla", price_change=0.3)

    def test_get_menu_empty_catalog(self) -> None:
        """An empty catalog returns an empty list."""
        service = MenuService(catalog=[])
        result = service.get_menu()

        assert result == []

    def test_get_menu_uses_default_catalog(self) -> None:
        """When no catalog is provided, uses the default CATALOG."""
        from app.catalog.data import CATALOG

        service = MenuService()
        result = service.get_menu()

        assert len(result) == len(CATALOG)
        assert result[0].product == CATALOG[0].name
