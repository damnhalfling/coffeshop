"""Health check endpoint for the Coffee Shop API."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict:
    """Public health check endpoint. Returns service status."""
    return {"status": "ok"}
