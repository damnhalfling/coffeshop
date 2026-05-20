"""In-memory order storage.

Provides a simple dict-based store for Order persistence during the
application's lifetime. Data is not persisted across restarts.
"""

from app.errors import NotFoundError
from app.models.domain import Order


class OrderStore:
    """In-memory order store backed by a Python dictionary."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order to the store.

        Args:
            order: The Order instance to store. Uses order.id as the key.
        """
        self._orders[str(order.id)] = order

    def get_by_id(self, order_id: str) -> Order:
        """Retrieve an order by its ID.

        Args:
            order_id: The string representation of the order's UUID.

        Returns:
            The matching Order instance.

        Raises:
            NotFoundError: If no order exists with the given ID.
        """
        order = self._orders.get(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order
