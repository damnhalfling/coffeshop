"""Order endpoints for the Coffee Shop API."""

import uuid

from fastapi import APIRouter, Depends

from app.api.dependencies import require_role
from app.api.dependencies import get_order_service as _get_order_service
from app.errors import ValidationError
from app.models.domain import Order, Role
from app.models.requests import CreateOrderRequest
from app.models.responses import OrderItemResponse, OrderResponse
from app.services.order_service import OrderService

router = APIRouter(tags=["orders"])


def get_order_service() -> OrderService:
    """Dependency wrapper for OrderService injection."""
    return _get_order_service()


def _to_order_response(order: Order) -> OrderResponse:
    """Convert an Order domain model to an OrderResponse."""
    return OrderResponse(
        id=str(order.id),
        items=[
            OrderItemResponse(
                product=i.product,
                variation=i.variation,
                price=float(i.price),
            )
            for i in order.items
        ],
        total_price=float(order.total_price),
        status=order.status.value,
        created_at=order.created_at.isoformat(),
    )


def _validate_uuid(order_id: str) -> None:
    """Validate that a string is a valid UUID format.

    Raises:
        ValidationError: If the string is not a valid UUID.
    """
    try:
        uuid.UUID(order_id)
    except (ValueError, AttributeError):
        raise ValidationError(f"Invalid order ID format: {order_id}")


@router.post("/orders", response_model=OrderResponse, status_code=201)
async def create_order(
    request: CreateOrderRequest,
    _role: Role = Depends(require_role(Role.CUSTOMER)),
    order_service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    """Create a new order.

    Requires a valid JWT token (any role — customer or manager).
    Validates items against the catalog, processes payment, and persists the order.
    """
    order = await order_service.create_order(request.items)
    return _to_order_response(order)


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    _role: Role = Depends(require_role(Role.CUSTOMER)),
    order_service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    """Retrieve an order by ID.

    Requires a valid JWT token (any role — customer or manager).
    """
    _validate_uuid(order_id)
    order = order_service.get_order(order_id)
    return _to_order_response(order)


@router.patch("/orders/{order_id}/status", response_model=OrderResponse)
async def advance_order_status(
    order_id: str,
    _role: Role = Depends(require_role(Role.MANAGER)),
    order_service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    """Advance an order to the next status in the sequence.

    Requires a valid JWT token with Manager role.
    """
    _validate_uuid(order_id)
    order = await order_service.advance_status(order_id)
    return _to_order_response(order)
