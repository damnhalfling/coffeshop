"""Shared FastAPI dependencies for service injection.

Provides singleton-like instances of core services via dependency functions,
enabling clean dependency injection throughout the API layer.
"""

from functools import lru_cache

from app.infrastructure.auth import AuthService, require_role  # noqa: F401 — re-exported
from app.infrastructure.notification_client import NotificationClient
from app.infrastructure.payment_client import PaymentClient
from app.infrastructure.store import OrderStore
from app.services.menu_service import MenuService
from app.services.order_service import OrderService
from app.services.pricing_service import PricingService


@lru_cache
def get_order_store() -> OrderStore:
    """Return a singleton OrderStore instance (shared across requests)."""
    return OrderStore()


def get_pricing_service() -> PricingService:
    """Return a PricingService instance."""
    return PricingService()


def get_payment_client() -> PaymentClient:
    """Return a PaymentClient instance."""
    return PaymentClient()


def get_notification_client() -> NotificationClient:
    """Return a NotificationClient instance."""
    return NotificationClient()


def get_menu_service() -> MenuService:
    """Return a MenuService instance."""
    return MenuService()


def get_order_service(
    store: OrderStore | None = None,
    pricing_service: PricingService | None = None,
    payment_client: PaymentClient | None = None,
    notification_client: NotificationClient | None = None,
) -> OrderService:
    """Return an OrderService wired with all dependencies.

    Args:
        store: Optional OrderStore override (defaults to singleton).
        pricing_service: Optional PricingService override.
        payment_client: Optional PaymentClient override.
        notification_client: Optional NotificationClient override.

    Returns:
        A fully-configured OrderService instance.
    """
    return OrderService(
        store=store or get_order_store(),
        pricing_service=pricing_service or get_pricing_service(),
        payment_client=payment_client or get_payment_client(),
        notification_client=notification_client or get_notification_client(),
    )
