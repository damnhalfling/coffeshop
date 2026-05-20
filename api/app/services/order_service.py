"""Order service for the Coffee Shop Order Management API.

Orchestrates order lifecycle operations: creation, retrieval, and status
advancement. Coordinates between pricing, payment, notification, and storage.
"""

import logging
from datetime import datetime, timezone
from uuid import uuid4

from app.errors import InvalidTransitionError
from app.infrastructure.notification_client import NotificationClient
from app.infrastructure.payment_client import PaymentClient
from app.infrastructure.store import OrderStore
from app.models.domain import Order, OrderItem, OrderStatus, STATUS_TRANSITIONS
from app.models.requests import OrderItemRequest
from app.services.pricing_service import PricingService

logger = logging.getLogger(__name__)


class OrderService:
    """Orchestrates order lifecycle operations."""

    def __init__(
        self,
        store: OrderStore,
        pricing_service: PricingService,
        payment_client: PaymentClient,
        notification_client: NotificationClient,
    ) -> None:
        self._store = store
        self._pricing_service = pricing_service
        self._payment_client = payment_client
        self._notification_client = notification_client

    async def create_order(self, items: list[OrderItemRequest]) -> Order:
        """Validate items, calculate price, process payment, persist order.

        Args:
            items: List of order item requests with product and variation names.

        Returns:
            The created Order with status WAITING.

        Raises:
            CatalogError: If any item references an invalid product or variation.
            PaymentError: If the payment service fails or rejects the payment.
        """
        # Calculate total price (also validates catalog references)
        total = self._pricing_service.calculate_order_total(items)

        # Calculate individual item prices
        order_items = [
            OrderItem(
                product=item.product,
                variation=item.variation,
                price=self._pricing_service.calculate_item_price(item.product, item.variation),
            )
            for item in items
        ]

        # Process payment — if PaymentError is raised, it propagates
        # and the order is never created
        await self._payment_client.process_payment(float(total))

        # Create and persist the order
        order = Order(
            id=uuid4(),
            items=order_items,
            total_price=total,
            status=OrderStatus.WAITING,
            created_at=datetime.now(timezone.utc),
        )
        self._store.save(order)

        return order

    def get_order(self, order_id: str) -> Order:
        """Retrieve an order by ID.

        Args:
            order_id: The string representation of the order's UUID.

        Returns:
            The matching Order instance.

        Raises:
            NotFoundError: If no order exists with the given ID.
        """
        return self._store.get_by_id(order_id)

    async def advance_status(self, order_id: str) -> Order:
        """Move an order to the next status in the sequence.

        Args:
            order_id: The string representation of the order's UUID.

        Returns:
            The updated Order with the new status.

        Raises:
            NotFoundError: If no order exists with the given ID.
            InvalidTransitionError: If the order is in a terminal state.
        """
        order = self._store.get_by_id(order_id)

        next_status = STATUS_TRANSITIONS[order.status]
        if next_status is None:
            raise InvalidTransitionError(
                f"Order {order_id} is already in terminal state '{order.status.value}'"
            )

        # Update order status
        order.status = next_status
        self._store.save(order)

        # Send notification — ignore failures (best-effort)
        try:
            await self._notification_client.send_notification(next_status.value)
        except Exception as exc:
            logger.warning(
                "Failed to send notification for order %s status %s: %s",
                order_id,
                next_status.value,
                exc,
            )

        return order
