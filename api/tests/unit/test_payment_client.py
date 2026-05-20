"""Unit tests for PaymentClient."""

import pytest
import httpx
import respx

from app.config import Settings
from app.errors import PaymentError
from app.infrastructure.payment_client import PaymentClient


@pytest.fixture
def settings() -> Settings:
    """Create test settings with a mock payment URL."""
    return Settings(
        payment_url="https://challenge.trio.dev/api/v1/payment",
        connect_timeout=2.0,
        read_timeout=5.0,
    )


@pytest.fixture
def payment_client(settings: Settings) -> PaymentClient:
    """Create a PaymentClient with test settings."""
    return PaymentClient(settings=settings)


@pytest.mark.asyncio
class TestPaymentClient:
    """Tests for PaymentClient.process_payment."""

    @respx.mock
    async def test_successful_payment(self, payment_client: PaymentClient) -> None:
        """Payment returns True on 2xx response."""
        respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )

        result = await payment_client.process_payment(10.50)

        assert result is True

    @respx.mock
    async def test_successful_payment_sends_correct_payload(
        self, payment_client: PaymentClient
    ) -> None:
        """Payment POSTs {"value": amount} to the payment URL."""
        route = respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )

        await payment_client.process_payment(25.75)

        assert route.called
        request = route.calls[0].request
        assert request.url == "https://challenge.trio.dev/api/v1/payment"
        import json

        body = json.loads(request.content)
        assert body == {"value": 25.75}

    @respx.mock
    async def test_payment_failure_raises_payment_error(
        self, payment_client: PaymentClient
    ) -> None:
        """Non-2xx response raises PaymentError."""
        respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            return_value=httpx.Response(500, text="Internal Server Error")
        )

        with pytest.raises(PaymentError):
            await payment_client.process_payment(10.00)

    @respx.mock
    async def test_timeout_raises_payment_error(
        self, payment_client: PaymentClient
    ) -> None:
        """Timeout raises PaymentError."""
        respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            side_effect=httpx.ReadTimeout("Read timed out")
        )

        with pytest.raises(PaymentError, match="timed out"):
            await payment_client.process_payment(10.00)

    @respx.mock
    async def test_connection_error_raises_payment_error(
        self, payment_client: PaymentClient
    ) -> None:
        """Connection error raises PaymentError."""
        respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            side_effect=httpx.ConnectError("Connection refused")
        )

        with pytest.raises(PaymentError, match="unavailable"):
            await payment_client.process_payment(10.00)

    @respx.mock
    async def test_prints_response_to_terminal(
        self, payment_client: PaymentClient, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Full response is printed to terminal."""
        respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            return_value=httpx.Response(200, json={"receipt": "abc123"})
        )

        await payment_client.process_payment(5.00)

        captured = capsys.readouterr()
        assert "200" in captured.out
        assert "abc123" in captured.out

    @respx.mock
    async def test_prints_failure_response_to_terminal(
        self, payment_client: PaymentClient, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Failed response is also printed to terminal before raising."""
        respx.post("https://challenge.trio.dev/api/v1/payment").mock(
            return_value=httpx.Response(402, text="Payment Required")
        )

        with pytest.raises(PaymentError):
            await payment_client.process_payment(5.00)

        captured = capsys.readouterr()
        assert "402" in captured.out
        assert "Payment Required" in captured.out
