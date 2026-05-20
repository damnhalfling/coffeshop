"""JWT authentication and role-based authorization for the Coffee Shop API.

Provides AuthService for token validation and a require_role dependency factory
for enforcing role-based access control on FastAPI endpoints.
"""

from typing import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import Settings, get_settings
from app.errors import AuthenticationError, AuthorizationError
from app.models.domain import Role

# Security scheme for extracting Bearer token from Authorization header
_bearer_scheme = HTTPBearer(auto_error=False)


class AuthService:
    """Validates JWT tokens and extracts user role."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def decode_token(self, token: str) -> Role:
        """Decode and validate a JWT token, returning the user's role.

        Args:
            token: The raw JWT string.

        Returns:
            The Role enum value extracted from the token payload.

        Raises:
            AuthenticationError: If the token is invalid, expired, or missing
                the required role claim.
        """
        try:
            payload = jwt.decode(
                token,
                self._settings.jwt_secret_key,
                algorithms=[self._settings.jwt_algorithm],
            )
        except JWTError:
            raise AuthenticationError()

        role_value = payload.get("role")
        if role_value is None:
            raise AuthenticationError("Token missing role claim")

        try:
            return Role(role_value)
        except ValueError:
            raise AuthenticationError("Invalid role in token")


def require_role(required_role: Role) -> Callable:
    """Create a FastAPI dependency that enforces a specific role.

    Args:
        required_role: The minimum role required to access the endpoint.

    Returns:
        A FastAPI dependency function that validates the JWT and checks
        the user's role against the required role.
    """

    def _dependency(
        credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
        settings: Settings = Depends(get_settings),
    ) -> Role:
        if credentials is None:
            raise AuthenticationError()

        auth_service = AuthService(settings)
        user_role = auth_service.decode_token(credentials.credentials)

        if user_role != required_role and required_role == Role.MANAGER:
            raise AuthorizationError()

        return user_role

    return _dependency
