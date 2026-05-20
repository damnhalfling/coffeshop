"""Custom exception hierarchy for the Coffee Shop API.

All application errors inherit from AppError, which provides a consistent
interface with status_code and message attributes for the global exception
handler to produce uniform error responses.
"""


class AppError(Exception):
    """Base application error."""

    status_code: int = 500
    message: str = "Internal server error"

    def __init__(self, message: str | None = None) -> None:
        if message is not None:
            self.message = message
        super().__init__(self.message)


class NotFoundError(AppError):
    """Resource not found."""

    status_code = 404
    message = "Not found"


class ValidationError(AppError):
    """Invalid input data."""

    status_code = 400
    message = "Validation error"


class CatalogError(ValidationError):
    """Product or variation not in catalog."""

    message = "Invalid catalog reference"


class InvalidTransitionError(ValidationError):
    """Invalid order status transition."""

    message = "Invalid status transition"


class AuthenticationError(AppError):
    """Missing or invalid JWT."""

    status_code = 401
    message = "Authentication required"


class AuthorizationError(AppError):
    """Insufficient permissions."""

    status_code = 403
    message = "Insufficient permissions"


class PaymentError(AppError):
    """Payment service failure."""

    status_code = 502
    message = "Payment processing failed"
