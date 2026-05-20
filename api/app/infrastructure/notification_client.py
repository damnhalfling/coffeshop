"""Notification service client for sending order status updates.

Integrates with the external notification service via HTTP POST requests.
Prints full responses to terminal as required by the specification.
Handles failures gracefully — logs and continues without failing the request.
"""

import httpx

from app.config import Settings, get_settings


class NotificationClient:
    """Async client for the external notification service.

    Unlike PaymentClient, this client handles errors gracefully:
    failures are logged but do not raise exceptions, since notifications
    are best-effort and should not block order status updates.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    async def send_notification(self, status: str) -> bool:
        """Send a status notification to the external service.

        Posts {"status": status} to the configured notification URL.
        Prints the full response (status code and body) to terminal.

        Args:
            status: The order status to notify about.

        Returns:
            True if the notification was sent successfully (2xx response).
            False if the notification failed for any reason.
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
                    self._settings.notification_url,
                    json={"status": status},
                )

            # Print full response to terminal (Requirement 5.5)
            print(f"Notification response: status={response.status_code}, body={response.text}")

            if response.is_success:
                return True

            print(f"Notification failed with status {response.status_code}: {response.text}")
            return False

        except httpx.TimeoutException as exc:
            print(f"Notification timeout: {exc}")
            return False
        except httpx.ConnectError as exc:
            print(f"Notification connection error: {exc}")
            return False
        except httpx.HTTPError as exc:
            print(f"Notification HTTP error: {exc}")
            return False
