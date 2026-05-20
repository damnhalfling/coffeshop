"""Unit tests for JWT authentication and role-based authorization."""

from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt

from app.config import Settings
from app.errors import AuthenticationError, AuthorizationError
from app.infrastructure.auth import AuthService, require_role
from app.models.domain import Role


@pytest.fixture
def settings() -> Settings:
    """Test settings with a known secret key."""
    return Settings(jwt_secret_key="test-secret", jwt_algorithm="HS256")


@pytest.fixture
def auth_service(settings: Settings) -> AuthService:
    """AuthService configured with test settings."""
    return AuthService(settings)


def _make_token(
    role: str,
    secret: str = "test-secret",
    algorithm: str = "HS256",
    expired: bool = False,
    extra_claims: dict | None = None,
) -> str:
    """Helper to create JWT tokens for testing."""
    payload: dict = {"role": role}
    if expired:
        payload["exp"] = datetime(2020, 1, 1, tzinfo=timezone.utc)
    else:
        payload["exp"] = datetime.now(timezone.utc) + timedelta(hours=1)
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, secret, algorithm=algorithm)


class TestAuthServiceDecodeToken:
    """Tests for AuthService.decode_token method."""

    def test_valid_customer_token(self, auth_service: AuthService) -> None:
        """Valid token with customer role returns Role.CUSTOMER."""
        token = _make_token("customer")
        result = auth_service.decode_token(token)
        assert result == Role.CUSTOMER

    def test_valid_manager_token(self, auth_service: AuthService) -> None:
        """Valid token with manager role returns Role.MANAGER."""
        token = _make_token("manager")
        result = auth_service.decode_token(token)
        assert result == Role.MANAGER

    def test_expired_token_raises_authentication_error(
        self, auth_service: AuthService
    ) -> None:
        """Expired token raises AuthenticationError."""
        token = _make_token("customer", expired=True)
        with pytest.raises(AuthenticationError):
            auth_service.decode_token(token)

    def test_malformed_token_raises_authentication_error(
        self, auth_service: AuthService
    ) -> None:
        """Malformed token string raises AuthenticationError."""
        with pytest.raises(AuthenticationError):
            auth_service.decode_token("not-a-valid-jwt")

    def test_wrong_signature_raises_authentication_error(
        self, auth_service: AuthService
    ) -> None:
        """Token signed with wrong key raises AuthenticationError."""
        token = _make_token("customer", secret="wrong-secret")
        with pytest.raises(AuthenticationError):
            auth_service.decode_token(token)

    def test_missing_role_claim_raises_authentication_error(
        self, settings: Settings
    ) -> None:
        """Token without role claim raises AuthenticationError."""
        payload = {"sub": "user123", "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
        token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
        auth_service = AuthService(settings)
        with pytest.raises(AuthenticationError, match="Token missing role claim"):
            auth_service.decode_token(token)

    def test_invalid_role_value_raises_authentication_error(
        self, auth_service: AuthService
    ) -> None:
        """Token with unrecognized role value raises AuthenticationError."""
        token = _make_token("admin")
        with pytest.raises(AuthenticationError, match="Invalid role in token"):
            auth_service.decode_token(token)

    def test_empty_string_token_raises_authentication_error(
        self, auth_service: AuthService
    ) -> None:
        """Empty string raises AuthenticationError."""
        with pytest.raises(AuthenticationError):
            auth_service.decode_token("")
