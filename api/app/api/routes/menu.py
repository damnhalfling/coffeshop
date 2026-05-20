"""Menu endpoint for the Coffee Shop API."""

from fastapi import APIRouter, Depends

from app.api.dependencies import get_menu_service, require_role
from app.models.domain import Role
from app.models.responses import MenuProductResponse
from app.services.menu_service import MenuService

router = APIRouter(tags=["menu"])


@router.get("/menu", response_model=list[MenuProductResponse])
async def get_menu(
    _role: Role = Depends(require_role(Role.CUSTOMER)),
    menu_service: MenuService = Depends(get_menu_service),
) -> list[MenuProductResponse]:
    """Return the full product catalog.

    Requires a valid JWT token (any role — customer or manager).
    """
    return menu_service.get_menu()
