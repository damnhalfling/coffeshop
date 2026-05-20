"""Core domain models for the Coffee Shop Order Management API."""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel


class Role(str, Enum):
    """User roles for access control."""

    CUSTOMER = "customer"
    MANAGER = "manager"


class OrderStatus(str, Enum):
    """Sequential order status states."""

    WAITING = "waiting"
    PREPARATION = "preparation"
    READY = "ready"
    DELIVERED = "delivered"


# Status transition map — enforces the strict sequence
STATUS_TRANSITIONS: dict[OrderStatus, OrderStatus | None] = {
    OrderStatus.WAITING: OrderStatus.PREPARATION,
    OrderStatus.PREPARATION: OrderStatus.READY,
    OrderStatus.READY: OrderStatus.DELIVERED,
    OrderStatus.DELIVERED: None,  # Terminal state
}


class Variation(BaseModel):
    """A product variation with its price adjustment."""

    name: str
    price_change: Decimal


class Product(BaseModel):
    """A menu product with base price and available variations."""

    name: str
    base_price: Decimal
    variations: list[Variation]


class OrderItem(BaseModel):
    """A single item in an order with computed price."""

    product: str
    variation: str
    price: Decimal  # Computed: base_price + price_change


class Order(BaseModel):
    """A customer order containing one or more items."""

    id: UUID
    items: list[OrderItem]
    total_price: Decimal
    status: OrderStatus = OrderStatus.WAITING
    created_at: datetime
