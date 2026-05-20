"""Response body schemas for the Coffee Shop Order Management API."""

from pydantic import BaseModel


class VariationResponse(BaseModel):
    """Response schema for a product variation."""

    name: str
    price_change: float


class MenuProductResponse(BaseModel):
    """Response schema for a product in the menu."""

    product: str
    base_price: float
    variations: list[VariationResponse]


class OrderItemResponse(BaseModel):
    """Response schema for a single item in an order."""

    product: str
    variation: str
    price: float


class OrderResponse(BaseModel):
    """Response schema for a complete order."""

    id: str
    items: list[OrderItemResponse]
    total_price: float
    status: str
    created_at: str


class ErrorResponse(BaseModel):
    """Response schema for error responses."""

    error: str
