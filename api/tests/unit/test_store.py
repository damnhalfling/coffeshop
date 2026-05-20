"""Unit tests for the in-memory OrderStore."""

from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest

from app.errors import NotFoundError
from app.infrastructure.store import OrderStore
from app.models.domain import Order, OrderItem, OrderStatus


def _make_order(**kwargs) -> Order:
    """Create a sample Order with sensible defaults."""
    defaults = {
        "id": uuid4(),
        "items": [OrderItem(product="Latte", variation="Vanilla", price=Decimal("4.30"))],
        "total_price": Decimal("4.30"),
        "status": OrderStatus.WAITING,
        "created_at": datetime.now(timezone.utc),
    }
    defaults.update(kwargs)
    return Order(**defaults)


class TestOrderStore:
    """Tests for OrderStore save and get_by_id methods."""

    def test_save_and_retrieve_order(self) -> None:
        store = OrderStore()
        order = _make_order()

        store.save(order)
        retrieved = store.get_by_id(str(order.id))

        assert retrieved == order

    def test_get_by_id_raises_not_found_for_missing_order(self) -> None:
        store = OrderStore()
        missing_id = str(uuid4())

        with pytest.raises(NotFoundError) as exc_info:
            store.get_by_id(missing_id)

        assert missing_id in exc_info.value.message

    def test_save_overwrites_existing_order(self) -> None:
        store = OrderStore()
        order = _make_order()
        store.save(order)

        # Update the order status and save again
        updated = order.model_copy(update={"status": OrderStatus.PREPARATION})
        store.save(updated)

        retrieved = store.get_by_id(str(order.id))
        assert retrieved.status == OrderStatus.PREPARATION

    def test_multiple_orders_stored_independently(self) -> None:
        store = OrderStore()
        order1 = _make_order()
        order2 = _make_order()

        store.save(order1)
        store.save(order2)

        assert store.get_by_id(str(order1.id)) == order1
        assert store.get_by_id(str(order2.id)) == order2
