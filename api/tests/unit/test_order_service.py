"""Unit tests for the OrderService."""

import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

from app.errors import InvalidTransitionError, NotFoundError, PaymentError, CatalogError
from app.infrastructure.notification_client import NotificationClient
from app.infrastructure.payment_client import PaymentClient
from app.infrastructure.store import OrderStore
from app.models.domain import Order, OrderStatus
from app.models.requests import OrderItemRequest
from app.services.order_service import OrderService
from app.services.pricing_service import PricingService


@pytest.fixture
def store():
    return OrderStore()


@pytest.fixture
def pricing_service():
    return PricingService()


@pytest.fixture
def payment_client():
    client = AsyncMock(spec=PaymentClient)
    client.process_payment = AsyncMock(return_value=True)
    return client


@pytest.fixture
def notification_client():
    client = AsyncMock(spec=NotificationClient)
    client.send_notification = AsyncMock(return_value=True)
    return client


@pytest.fixture
def order_service(store, pricing_service, payment_client, notification_client):
    return OrderService(
        store=store,
        pricing_service=pricing_service,
        payment_client=payment_client,
        notification_client=notification_client,
    )


@pytest.mark.asyncio
async def test_create_order_success(order_service, payment_client, store):
    """Test successful order creation with valid items and payment."""
    items = [
        OrderItemRequest(product="Latte", variation="Vanilla"),
        OrderItemRequest(product="Espresso", variation="Single Shot"),
    ]

    order = await order_service.create_order(items)

    assert order.status == OrderStatus.WAITING
    assert len(order.items) == 2
    assert order.items[0].product == "Latte"
    assert order.items[0].variation == "Vanilla"
    assert order.items[0].price == Decimal("4.30")  # 4.00 + 0.30
    assert order.items[1].product == "Espresso"
    assert order.items[1].variation == "Single Shot"
    assert order.total_price == order.items[0].price + order.items[1].price
    assert order.id is not None
    assert order.created_at is not None

    # Verify payment was called with correct amount
    payment_client.process_payment.assert_called_once_with(float(order.total_price))

    # Verify order was persisted
    stored_order = store.get_by_id(str(order.id))
    assert stored_order.id == order.id


@pytest.mark.asyncio
async def test_create_order_payment_failure(order_service, payment_client, store):
    """Test that payment failure prevents order creation."""
    payment_client.process_payment = AsyncMock(side_effect=PaymentError("Payment declined"))

    items = [OrderItemRequest(product="Latte", variation="Vanilla")]

    with pytest.raises(PaymentError):
        await order_service.create_order(items)

    # Verify no order was persisted
    assert store._orders == {}


@pytest.mark.asyncio
async def test_create_order_invalid_catalog_reference(order_service):
    """Test that invalid product/variation raises CatalogError."""
    items = [OrderItemRequest(product="NonExistent", variation="Vanilla")]

    with pytest.raises(CatalogError):
        await order_service.create_order(items)


def test_get_order_success(order_service, store):
    """Test retrieving an existing order by ID."""
    from datetime import datetime, timezone
    from uuid import uuid4

    order = Order(
        id=uuid4(),
        items=[],
        total_price=Decimal("4.30"),
        status=OrderStatus.WAITING,
        created_at=datetime.now(timezone.utc),
    )
    store.save(order)

    result = order_service.get_order(str(order.id))
    assert result.id == order.id
    assert result.total_price == Decimal("4.30")


def test_get_order_not_found(order_service):
    """Test that retrieving a non-existent order raises NotFoundError."""
    with pytest.raises(NotFoundError):
        order_service.get_order("00000000-0000-0000-0000-000000000000")


@pytest.mark.asyncio
async def test_advance_status_waiting_to_preparation(order_service, store, notification_client):
    """Test advancing order from waiting to preparation."""
    from datetime import datetime, timezone
    from uuid import uuid4

    order = Order(
        id=uuid4(),
        items=[],
        total_price=Decimal("4.30"),
        status=OrderStatus.WAITING,
        created_at=datetime.now(timezone.utc),
    )
    store.save(order)

    result = await order_service.advance_status(str(order.id))

    assert result.status == OrderStatus.PREPARATION
    notification_client.send_notification.assert_called_once_with("preparation")


@pytest.mark.asyncio
async def test_advance_status_full_sequence(order_service, store, notification_client):
    """Test advancing order through the full status sequence."""
    from datetime import datetime, timezone
    from uuid import uuid4

    order = Order(
        id=uuid4(),
        items=[],
        total_price=Decimal("4.30"),
        status=OrderStatus.WAITING,
        created_at=datetime.now(timezone.utc),
    )
    store.save(order)
    order_id = str(order.id)

    result = await order_service.advance_status(order_id)
    assert result.status == OrderStatus.PREPARATION

    result = await order_service.advance_status(order_id)
    assert result.status == OrderStatus.READY

    result = await order_service.advance_status(order_id)
    assert result.status == OrderStatus.DELIVERED


@pytest.mark.asyncio
async def test_advance_status_terminal_state(order_service, store):
    """Test that advancing a delivered order raises InvalidTransitionError."""
    from datetime import datetime, timezone
    from uuid import uuid4

    order = Order(
        id=uuid4(),
        items=[],
        total_price=Decimal("4.30"),
        status=OrderStatus.DELIVERED,
        created_at=datetime.now(timezone.utc),
    )
    store.save(order)

    with pytest.raises(InvalidTransitionError):
        await order_service.advance_status(str(order.id))


@pytest.mark.asyncio
async def test_advance_status_not_found(order_service):
    """Test that advancing a non-existent order raises NotFoundError."""
    with pytest.raises(NotFoundError):
        await order_service.advance_status("00000000-0000-0000-0000-000000000000")


@pytest.mark.asyncio
async def test_advance_status_notification_failure(order_service, store, notification_client):
    """Test that notification failure does not prevent status advancement."""
    from datetime import datetime, timezone
    from uuid import uuid4

    notification_client.send_notification = AsyncMock(side_effect=Exception("Network error"))

    order = Order(
        id=uuid4(),
        items=[],
        total_price=Decimal("4.30"),
        status=OrderStatus.WAITING,
        created_at=datetime.now(timezone.utc),
    )
    store.save(order)

    # Should succeed despite notification failure
    result = await order_service.advance_status(str(order.id))
    assert result.status == OrderStatus.PREPARATION
