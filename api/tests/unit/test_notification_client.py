"""Unit tests for NotificationClient."""

import pytest
import httpx
import respx

from app.config import Settings
from app.infrastructure.notification_client import NotificationClient


@pytest.fixture
def settings() -> Settings:
    """Create test settings with a mock notification URL."""
    return Settings(
        notification_url="https://challenge.trio.dev/api/v1/notification",
        connect_timeout=2.0,
        read_timeout=5.0,
    )


@pytest.fixture
def notification_client(settings: Settings) -> NotificationClient:
    """Create a NotificationClient with test settings."""
    return NotificationClient(settings=settings)


@pytest.mark.asyncio
class TestNotificationClient:
    """Tests for NotificationClient.send_notification."""

    @respx.mock
    async def test_successful_notification(self, notification_client: NotificationClient) -> None:
        """Notification returns True on 2xx response."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )

        result = await notification_client.send_notification("preparation")

        assert result is True

    @respx.mock
    async def test_sends_correct_payload(
        self, notification_client: NotificationClient
    ) -> None:
        """Notification POSTs {"status": status} to the notification URL."""
        import json

        route = respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )

        await notification_client.send_notification("ready")

        assert route.called
        request = route.calls[0].request
        assert request.url == "https://challenge.trio.dev/api/v1/notification"
        body = json.loads(request.content)
        assert body == {"status": "ready"}

    @respx.mock
    async def test_failure_returns_false_not_raises(
        self, notification_client: NotificationClient
    ) -> None:
        """Non-2xx response returns False without raising."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            return_value=httpx.Response(500, text="Internal Server Error")
        )

        result = await notification_client.send_notification("preparation")

        assert result is False

    @respx.mock
    async def test_timeout_returns_false(
        self, notification_client: NotificationClient
    ) -> None:
        """Timeout returns False without raising."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            side_effect=httpx.ReadTimeout("Read timed out")
        )

        result = await notification_client.send_notification("preparation")

        assert result is False

    @respx.mock
    async def test_connection_error_returns_false(
        self, notification_client: NotificationClient
    ) -> None:
        """Connection error returns False without raising."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            side_effect=httpx.ConnectError("Connection refused")
        )

        result = await notification_client.send_notification("preparation")

        assert result is False

    @respx.mock
    async def test_prints_response_to_terminal(
        self, notification_client: NotificationClient, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Full response is printed to terminal on success."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            return_value=httpx.Response(200, json={"delivered": True})
        )

        await notification_client.send_notification("delivered")

        captured = capsys.readouterr()
        assert "200" in captured.out
        assert "delivered" in captured.out

    @respx.mock
    async def test_prints_failure_to_terminal(
        self, notification_client: NotificationClient, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Failed response is printed to terminal."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            return_value=httpx.Response(503, text="Service Unavailable")
        )

        await notification_client.send_notification("preparation")

        captured = capsys.readouterr()
        assert "503" in captured.out
        assert "Service Unavailable" in captured.out

    @respx.mock
    async def test_prints_timeout_to_terminal(
        self, notification_client: NotificationClient, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Timeout error is printed to terminal."""
        respx.post("https://challenge.trio.dev/api/v1/notification").mock(
            side_effect=httpx.ReadTimeout("Read timed out")
        )

        await notification_client.send_notification("preparation")

        captured = capsys.readouterr()
        assert "timeout" in captured.out.lower() or "Timeout" in captured.out
