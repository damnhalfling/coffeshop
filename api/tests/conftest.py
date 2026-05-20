"""Shared test fixtures and Hypothesis configuration for the Coffee Shop API test suite."""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import httpx
import pytest
from hypothesis import Phase, settings
from jose import jwt

from app.api.dependencies import get_order_service
from app.api.routes.orders import get_order_service as route_get_order_service
from app.infrastructure.notification_client import NotificationClient
from app.infrastructure.payment_client import PaymentClient
from app.infrastructure.store import OrderStore
from app.main import app
from app.services.order_service import OrderService
from app.services.pricing_service import PricingService

# ---------------------------------------------------------------------------
# Hypothesis profile configuration
# ---------------------------------------------------------------------------
settings.register_profile("dev", max_examples=100)
settings.register_profile(
    "ci", max_examples=200, phases=[Phase.generate, Phase.shrink]
)
settings.load_profile("dev")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
TEST_SECRET_KEY = "test-secret"
JWT_ALGORITHM = "HS256"


# ---------------------------------------------------------------------------
# JWT token fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def customer_token() -> str:
    """Generate a valid JWT token with role='customer'."""
    payload = {
        "role": "customer",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, TEST_SECRET_KEY, algorithm=JWT_ALGORITHM)


@pytest.fixture
def manager_token() -> str:
    """Generate a valid JWT token with role='manager'."""
    payload = {
        "role": "manager",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, TEST_SECRET_KEY, algorithm=JWT_ALGORITHM)


@pytest.fixture
def auth_headers_customer(customer_token: str) -> dict[str, str]:
    """Authorization headers with a customer Bearer token."""
    return {"Authorization": f"Bearer {customer_token}"}


@pytest.fixture
def auth_headers_manager(manager_token: str) -> dict[str, str]:
    """Authorization headers with a manager Bearer token."""
    return {"Authorization": f"Bearer {manager_token}"}


# ---------------------------------------------------------------------------
# Mock service fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def mock_payment_client() -> AsyncMock:
    """AsyncMock of PaymentClient that returns True by default."""
    mock = AsyncMock(spec=PaymentClient)
    mock.process_payment.return_value = True
    return mock


@pytest.fixture
def mock_notification_client() -> AsyncMock:
    """AsyncMock of NotificationClient that returns True by default."""
    mock = AsyncMock(spec=NotificationClient)
    mock.send_notification.return_value = True
    return mock


# ---------------------------------------------------------------------------
# Test client fixture with dependency overrides
# ---------------------------------------------------------------------------
@pytest.fixture
async def test_client(
    mock_payment_client: AsyncMock,
    mock_notification_client: AsyncMock,
) -> httpx.AsyncClient:
    """Async HTTP test client with mocked payment and notification services.

    Overrides the order service dependency to inject mock external clients
    while keeping real OrderStore, PricingService, and MenuService.
    """
    # Use real services for store, pricing, and menu
    store = OrderStore()
    pricing_service = PricingService()

    def _override_order_service() -> OrderService:
        return OrderService(
            store=store,
            pricing_service=pricing_service,
            payment_client=mock_payment_client,
            notification_client=mock_notification_client,
        )

    # Override both the top-level and route-level dependency
    app.dependency_overrides[get_order_service] = _override_order_service
    app.dependency_overrides[route_get_order_service] = _override_order_service

    # Override settings to use test secret key
    from app.config import Settings, get_settings

    test_settings = Settings(jwt_secret_key=TEST_SECRET_KEY)

    app.dependency_overrides[get_settings] = lambda: test_settings

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    # Clean up overrides after test
    app.dependency_overrides.clear()
