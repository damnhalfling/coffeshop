"""Menu service for retrieving the product catalog."""

from app.catalog.data import CATALOG
from app.models.domain import Product
from app.models.responses import MenuProductResponse, VariationResponse


class MenuService:
    """Provides menu retrieval logic over the product catalog."""

    def __init__(self, catalog: list[Product] = CATALOG) -> None:
        self._catalog = catalog

    def get_menu(self) -> list[MenuProductResponse]:
        """Return the full catalog as a list of MenuProductResponse models."""
        return [
            MenuProductResponse(
                product=product.name,
                base_price=float(product.base_price),
                variations=[
                    VariationResponse(
                        name=variation.name,
                        price_change=float(variation.price_change),
                    )
                    for variation in product.variations
                ],
            )
            for product in self._catalog
        ]
