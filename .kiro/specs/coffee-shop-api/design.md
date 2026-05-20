# Technical Design Document: Coffee Shop Order Management API

## Overview

This document describes the technical design for a RESTful coffee shop order management API built with Python. The API enables customers to browse a product catalog, place orders with customizable variations, and allows managers to manage order lifecycle transitions. The system integrates with external payment and notification services, enforces role-based access control via JWT, and maintains an in-memory product catalog with configurable pricing.

### Technology Choices

**Framework: FastAPI**

FastAPI is selected over alternatives (Flask, Django REST Framework) for the following reasons:

1. **Automatic request validation** via Pydantic models — reduces boilerplate for input validation (Requirement 7) and produces clear error messages out of the box
2. **OpenAPI documentation** generated automatically — demonstrates API design maturity without extra effort
3. **Async-first design** — natural fit for calling external payment/notification services without blocking
4. **Type safety** — Python type hints enforced at runtime, catching bugs early and serving as living documentation
5. **Dependency injection system** — clean pattern for JWT authentication middleware and service layer composition
6. **Performance** — one of the fastest Python frameworks, built on Starlette and Uvicorn

**Why not Flask?** Flask requires more manual wiring for validation, documentation, and async support. For a modern REST API demonstrating production quality, FastAPI provides more value with less code.

**Why not Django REST Framework?** DRF is heavyweight for this scope. It brings ORM, admin panel, and migration tooling that add complexity without benefit for an in-memory data store.

**Storage: In-Memory**

The requirements specify a fixed catalog and don't mention persistence across restarts. An in-memory store (Python dictionaries/lists) keeps the solution focused on API design, business logic, and integration patterns rather than database configuration. This is a deliberate trade-off: production systems would use PostgreSQL, but for this challenge the in-memory approach lets us demonstrate clean architecture without infrastructure overhead.

**Authentication: python-jose for JWT**

Standard library for JWT decoding in Python. We validate tokens and extract the role claim — we don't issue tokens (that's outside scope).

## Architecture

The application follows a **layered architecture** pattern that separates concerns cleanly:

```
┌─────────────────────────────────────────────────┐
│                   API Layer                       │
│         (Routes / Request Handlers)              │
├─────────────────────────────────────────────────┤
│               Service Layer                      │
│      (Business Logic / Orchestration)            │
├─────────────────────────────────────────────────┤
│              Domain Layer                         │
│        (Models / Validation Rules)               │
├─────────────────────────────────────────────────┤
│            Infrastructure Layer                   │
│   (External Services / Data Store / Auth)        │
└─────────────────────────────────────────────────┘
```

```mermaid
graph TD
    Client[Client] -->|HTTP + JWT| API[API Layer<br/>FastAPI Routes]
    API -->|Dependency Injection| Auth[Auth Middleware<br/>JWT Validation]
    API --> OrderService[Order Service]
    API --> MenuService[Menu Service]
    OrderService --> PaymentClient[Payment Client]
    OrderService --> NotificationClient[Notification Client]
    OrderService --> OrderStore[Order Store<br/>In-Memory]
    MenuService --> Catalog[Product Catalog<br/>In-Memory]
    
    style Auth fill:#f9f,stroke:#333
    style PaymentClient fill:#bbf,stroke:#333
    style NotificationClient fill:#bbf,stroke:#333
```

### Design Decisions

1. **Dependency Injection over global state**: FastAPI's `Depends()` system wires services together, making testing trivial (swap real clients for mocks)
2. **Service layer owns business logic**: Routes are thin — they parse requests, call services, and format responses. All validation and orchestration lives in services.
3. **External clients are abstractions**: Payment and notification integrations use protocol classes (Python Protocols or ABC), enabling mock implementations for testing
4. **Immutable catalog**: The product catalog is loaded once at startup and never mutated. This simplifies concurrency and testing.

## Components and Interfaces

### Project Structure

```
coffee-shop-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app creation, middleware, startup
│   ├── config.py               # Settings and configuration
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── menu.py         # GET /menu
│   │   │   ├── orders.py       # POST /orders, GET /orders/{id}, PATCH /orders/{id}/status
│   │   │   └── health.py       # GET /health (public)
│   │   └── dependencies.py     # Shared FastAPI dependencies (auth, services)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── domain.py           # Core domain models (Order, OrderItem, Product, etc.)
│   │   ├── requests.py         # Request body schemas
│   │   └── responses.py        # Response body schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── menu_service.py     # Menu/catalog business logic
│   │   ├── order_service.py    # Order creation, retrieval, status transitions
│   │   └── pricing_service.py  # Price calculation logic (isolated for testing)
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── auth.py             # JWT validation and role extraction
│   │   ├── payment_client.py   # External payment service integration
│   │   ├── notification_client.py  # External notification service integration
│   │   └── store.py            # In-memory order storage
│   └── catalog/
│       ├── __init__.py
│       └── data.py             # Static product catalog definition
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Shared fixtures
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_pricing.py     # Price calculation property tests
│   │   ├── test_order_service.py
│   │   ├── test_auth.py
│   │   └── test_validation.py
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── test_menu_api.py
│   │   ├── test_orders_api.py
│   │   └── test_auth_api.py
│   └── property/
│       ├── __init__.py
│       ├── test_pricing_properties.py
│       ├── test_order_properties.py
│       └── test_status_properties.py
├── requirements.txt
├── pyproject.toml
└── README.md
```

### Key Interfaces

#### Authentication Dependency

```python
from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

class AuthService:
    """Validates JWT tokens and extracts user role."""
    
    def decode_token(self, token: str) -> TokenPayload:
        """Decode and validate JWT. Returns payload with role."""
        ...

    def require_role(self, required_role: Role) -> Callable:
        """FastAPI dependency that enforces a minimum role."""
        ...
```

#### Order Service

```python
class OrderService:
    """Orchestrates order lifecycle operations."""
    
    def __init__(
        self,
        store: OrderStore,
        catalog: ProductCatalog,
        pricing: PricingService,
        payment_client: PaymentClient,
        notification_client: NotificationClient,
    ): ...

    async def create_order(self, items: list[OrderItemRequest]) -> Order:
        """Validate items, calculate price, process payment, persist order."""
        ...

    def get_order(self, order_id: str) -> Order:
        """Retrieve order by ID. Raises NotFoundError if missing."""
        ...

    async def advance_status(self, order_id: str) -> Order:
        """Move order to next status. Raises InvalidTransitionError if not possible."""
        ...
```

#### External Service Clients (Protocol-based)

```python
from typing import Protocol

class PaymentClient(Protocol):
    async def process_payment(self, amount: float) -> PaymentResponse: ...

class NotificationClient(Protocol):
    async def send_notification(self, status: str) -> NotificationResponse: ...
```

#### Pricing Service (Pure function, highly testable)

```python
class PricingService:
    """Pure price calculation logic, isolated from side effects."""
    
    def __init__(self, catalog: ProductCatalog): ...

    def calculate_item_price(self, product_name: str, variation_name: str) -> Decimal:
        """Returns base_price + price_change for the given product/variation."""
        ...

    def calculate_order_total(self, items: list[OrderItemRequest]) -> Decimal:
        """Sum of all item prices. Raises CatalogError for invalid items."""
        ...
```

## Data Models

### Domain Models

```python
from decimal import Decimal
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field
from uuid import UUID

class Role(str, Enum):
    CUSTOMER = "customer"
    MANAGER = "manager"

class OrderStatus(str, Enum):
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
    name: str
    price_change: Decimal

class Product(BaseModel):
    name: str
    base_price: Decimal
    variations: list[Variation]

class OrderItem(BaseModel):
    product: str
    variation: str
    price: Decimal  # Computed: base_price + price_change

class Order(BaseModel):
    id: UUID
    items: list[OrderItem]
    total_price: Decimal
    status: OrderStatus = OrderStatus.WAITING
    created_at: datetime
```

### Request Schemas

```python
class OrderItemRequest(BaseModel):
    product: str = Field(..., min_length=1, description="Product name from catalog")
    variation: str = Field(..., min_length=1, description="Variation name for the product")

class CreateOrderRequest(BaseModel):
    items: list[OrderItemRequest] = Field(..., min_length=1, description="At least one item required")
```

### Response Schemas

```python
class OrderItemResponse(BaseModel):
    product: str
    variation: str
    price: float

class OrderResponse(BaseModel):
    id: str
    items: list[OrderItemResponse]
    total_price: float
    status: str
    created_at: str

class MenuProductResponse(BaseModel):
    product: str
    base_price: float
    variations: list[VariationResponse]

class VariationResponse(BaseModel):
    name: str
    price_change: float

class ErrorResponse(BaseModel):
    error: str
```

### Catalog Data Structure

The catalog is defined as a static Python data structure, loaded at application startup:

```python
CATALOG: list[Product] = [
    Product(
        name="Latte",
        base_price=Decimal("4.00"),
        variations=[
            Variation(name="Pumpkin Spice", price_change=Decimal("0.50")),
            Variation(name="Vanilla", price_change=Decimal("0.30")),
            Variation(name="Hazelnut", price_change=Decimal("0.40")),
        ],
    ),
    # ... remaining products
]
```

**Design decision: Decimal for money.** Using `Decimal` instead of `float` for all price calculations avoids floating-point precision errors. Responses serialize to `float` for JSON compatibility, but internal calculations use `Decimal` for correctness.


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Invalid tokens are rejected

*For any* string that is not a validly signed JWT (malformed, expired, wrong signature, empty, or missing), the API SHALL return a 401 Unauthorized response regardless of the endpoint called.

**Validates: Requirements 1.1**

### Property 2: Customers cannot perform manager actions

*For any* valid JWT with role "customer" and any manager-only endpoint (PATCH /orders/{id}/status), the API SHALL return a 403 Forbidden response.

**Validates: Requirements 1.4, 5.6**

### Property 3: Order price calculation correctness

*For any* list of valid order items (where each item references a product and variation that exist in the catalog), the total order price SHALL equal the sum of (base_price + price_change) for each item, computed independently.

**Validates: Requirements 3.1, 6.1, 6.2, 6.4**

### Property 4: Successful payment creates order in Waiting status

*For any* valid order request where the payment service returns success, the API SHALL create an order with status "waiting" and return it with all required fields (id, items, variations, prices, total, status, timestamp).

**Validates: Requirements 3.4, 3.6**

### Property 5: Failed payment prevents order creation

*For any* valid order request where the payment service returns a failure, the API SHALL NOT persist the order and SHALL return an error response.

**Validates: Requirements 3.5**

### Property 6: Invalid catalog references are rejected

*For any* order item request containing a product name or variation name that does not exist in the catalog, the API SHALL return a 400 Bad Request response with a descriptive error message.

**Validates: Requirements 3.7**

### Property 7: Order retrieval round-trip

*For any* order that has been successfully created, retrieving it via GET /orders/{id} SHALL return all original data unchanged: items, variations, individual prices, total price, status, and creation timestamp. Furthermore, recalculating the total from the stored items SHALL produce the same total_price.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 6.3**

### Property 8: Non-existent orders return 404

*For any* UUID that does not correspond to a stored order, both GET /orders/{id} and PATCH /orders/{id}/status SHALL return a 404 Not Found response.

**Validates: Requirements 4.7, 5.7**

### Property 9: Status advancement follows strict sequence

*For any* order in a non-terminal status (waiting, preparation, or ready), advancing the status SHALL produce exactly the next status in the sequence: waiting→preparation, preparation→ready, ready→delivered.

**Validates: Requirements 5.1, 5.2**

### Property 10: Terminal status rejects advancement

*For any* order in "delivered" status, attempting to advance the status SHALL return a 400 Bad Request response indicating the order is already completed.

**Validates: Requirements 5.8**

### Property 11: Invalid order ID format is rejected

*For any* string that is not a valid UUID format, requests to /orders/{id} or /orders/{id}/status SHALL return a 400 Bad Request response.

**Validates: Requirements 7.4**

### Property 12: Missing required fields are identified

*For any* order creation request where one or more required fields (product, variation) are removed from an item, the API SHALL return a 400 Bad Request response that identifies the missing field.

**Validates: Requirements 7.5, 7.2, 7.3**

### Property 13: Error responses have consistent structure

*For any* request that produces an error (4xx or 5xx), the response body SHALL be a JSON object containing an "error" field with a non-empty string value.

**Validates: Requirements 8.1**

## Error Handling

### Error Hierarchy

```python
class AppError(Exception):
    """Base application error."""
    status_code: int = 500
    message: str = "Internal server error"

class NotFoundError(AppError):
    """Resource not found."""
    status_code = 404

class ValidationError(AppError):
    """Invalid input data."""
    status_code = 400

class CatalogError(ValidationError):
    """Product or variation not in catalog."""
    pass

class InvalidTransitionError(ValidationError):
    """Invalid order status transition."""
    pass

class AuthenticationError(AppError):
    """Missing or invalid JWT."""
    status_code = 401

class AuthorizationError(AppError):
    """Insufficient permissions."""
    status_code = 403

class PaymentError(AppError):
    """Payment service failure."""
    status_code = 502
```

### Global Exception Handler

FastAPI exception handlers catch all errors and produce consistent responses:

```python
@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message},
    )

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Extract first error, format as descriptive message
    return JSONResponse(
        status_code=400,
        content={"error": format_validation_error(exc)},
    )

@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    # Log the full exception internally
    logger.exception("Unhandled error")
    # Return generic message — never expose internals
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"},
    )
```

### Error Response Contract

All error responses follow this structure:

```json
{
  "error": "Descriptive error message"
}
```

This is enforced by the global exception handlers — no route can accidentally return a different error format.

### External Service Error Handling

- **Payment service failure**: Logged to terminal (Requirement 3.3), order is NOT created, 502 returned to client
- **Notification service failure**: Logged to terminal (Requirement 5.5), status update still succeeds (notification is best-effort, not transactional)
- **Timeout handling**: httpx client configured with reasonable timeouts (5s connect, 10s read)

## Testing Strategy

### Testing Framework and Tools

| Tool | Purpose |
|------|---------|
| **pytest** | Test runner and fixture management |
| **hypothesis** | Property-based testing library |
| **httpx** | Async HTTP client for integration tests (FastAPI TestClient) |
| **pytest-asyncio** | Async test support |
| **respx** | Mock external HTTP services |

### Test Layers

#### 1. Unit Tests (tests/unit/)

Focus on isolated business logic with mocked dependencies:

- **Pricing service**: Verify calculation correctness for all catalog items
- **Order service**: Test order creation flow, status transitions, error cases
- **Auth service**: Token validation, role extraction, error handling
- **Input validation**: Pydantic model validation behavior

#### 2. Property-Based Tests (tests/property/)

Using **Hypothesis** library with minimum 100 iterations per property:

- **test_pricing_properties.py**: Properties 3 (price calculation), 7 (round-trip)
- **test_order_properties.py**: Properties 4, 5, 6, 8 (order lifecycle)
- **test_status_properties.py**: Properties 9, 10 (state machine)
- **test_validation_properties.py**: Properties 11, 12, 13 (input validation and error format)
- **test_auth_properties.py**: Properties 1, 2 (authentication/authorization)

Each test is tagged with:
```python
@settings(max_examples=100)
@given(...)
def test_property_name():
    """Feature: coffee-shop-api, Property N: [property text]"""
    ...
```

#### 3. Integration Tests (tests/integration/)

Full HTTP request/response cycle through FastAPI TestClient:

- **test_menu_api.py**: Verify complete menu response matches catalog (Requirements 2.1-2.5)
- **test_orders_api.py**: End-to-end order creation, retrieval, status updates with mocked external services
- **test_auth_api.py**: Authentication and authorization enforcement across all endpoints

#### 4. Edge Case Tests (covered by property generators)

The Hypothesis generators are configured to include edge cases:
- Empty items list (Requirement 7.1)
- Missing fields (Requirements 7.2, 7.3)
- Whitespace-only strings
- Very long strings
- Unicode characters in product/variation names

### Test Configuration

```python
# conftest.py
from hypothesis import settings, Phase

# Global Hypothesis settings
settings.register_profile("ci", max_examples=200, phases=[Phase.generate, Phase.shrink])
settings.register_profile("dev", max_examples=100)
settings.load_profile("dev")
```

### Coverage Goals

- **Unit + Property tests**: ≥90% line coverage on service and domain layers
- **Integration tests**: All API endpoints covered with happy path and primary error cases
- **Property tests**: All 13 correctness properties implemented and passing

### What We Don't Test

- External service actual behavior (payment/notification APIs) — mocked in all tests
- JWT token issuance — outside scope, we only validate
- Concurrent access patterns — in-memory store is single-process for this challenge
