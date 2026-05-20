"""FastAPI application factory for Coffee Shop Order Management API."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.errors import AppError

logger = logging.getLogger(__name__)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Handle all AppError subclasses with appropriate status code and message."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message},
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle FastAPI request validation errors with a descriptive message."""
    errors = exc.errors()
    if errors:
        first_error = errors[0]
        loc = first_error.get("loc", ())
        # Filter out 'body' from location path for cleaner messages
        field_parts = [str(part) for part in loc if part != "body"]
        field = " -> ".join(field_parts) if field_parts else "input"
        msg = first_error.get("msg", "Invalid value")
        message = f"Field '{field}': {msg}"
    else:
        message = "Validation error"

    return JSONResponse(
        status_code=400,
        content={"error": message},
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all unhandled exceptions, log details, return generic message."""
    logger.exception("Unhandled error")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"},
    )


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Coffee Shop API",
        description="RESTful API for coffee shop order management. "
        "Browse the menu, place orders with customizable variations, "
        "and manage order lifecycle transitions.",
        version="1.0.0",
    )

    # Register routers
    from app.api.routes import health, menu, orders

    app.include_router(health.router)
    app.include_router(menu.router)
    app.include_router(orders.router)

    # Register exception handlers
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)

    return app


app = create_app()
