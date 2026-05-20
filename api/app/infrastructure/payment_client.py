"""Payment service client for processing order payments.

Integrates with the external payment service via HTTP POST requests.
Prints full responses to terminal as required by the specification.
"""

import httpx

from app.config import Settings, get_settings
from app.errors import PaymentError


class PaymentClient:
    """Async client for the external payment service."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    async def process_payment(self, amount: float) -> bool:
        """Process a payment for the given amount.

        Posts {"value": amount} to the configured payment URL.
        Prints the full response (status code and body) to terminal.

        Args:
            amount: The payment amount to charge.

        Returns:
            True if the payment was successful (2xx response).

        Raises:
            PaymentError: If the payment fails due to non-2xx response,
                timeout, or connection error.
        """
        timeout = httpx.Timeout(
            connect=self._settings.connect_timeout,
            read=self._settings.read_timeout,
            write=5.0,
            pool=5.0,
        )

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    self._settings.payment_url,
                    json={"value": amount},
                )

            # Print full response to terminal (Requirement 3.3)
            print(f"Payment response: status={response.status_code}, body={response.text}")

            if response.is_success:
                return True

            raise PaymentError(
                f"Payment failed with status {response.status_code}: {response.text}"
            )

        except httpx.TimeoutException as exc:
            print(f"Payment timeout: {exc}")
            raise PaymentError("Payment service timed out") from exc
        except httpx.ConnectError as exc:
            print(f"Payment connection error: {exc}")
            raise PaymentError("Payment service unavailable") from exc
        except httpx.HTTPError as exc:
            if isinstance(exc, httpx.TimeoutException):
                raise
            print(f"Payment HTTP error: {exc}")
            raise PaymentError(f"Payment request failed: {exc}") from exc
