"""Request body schemas for the Coffee Shop Order Management API."""

from pydantic import BaseModel, Field


class OrderItemRequest(BaseModel):
    """Schema for a single order item in a create order request."""

    product: str = Field(..., min_length=1, description="Product name from catalog")
    variation: str = Field(..., min_length=1, description="Variation name for the product")


class CreateOrderRequest(BaseModel):
    """Schema for creating a new order."""

    items: list[OrderItemRequest] = Field(
        ..., min_length=1, description="At least one item required"
    )
