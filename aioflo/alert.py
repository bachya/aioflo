"""Define /alerts endpoints."""

from collections.abc import Awaitable, Callable

from .const import API_V2_BASE


class Alert:
    """Define an object to handle the endpoints."""

    def __init__(self, request: Callable[..., Awaitable]) -> None:
        """Initialize."""
        self._request: Callable[..., Awaitable] = request

    async def get_triggered(self, device_id: str) -> dict:
        """Get the alerts that are currently triggered (pending) for a device.

        Each item includes the alarm id and severity, a display title and
        message, and when it was raised.
        """
        return await self._request(
            "get",
            f"{API_V2_BASE}/alerts",
            params={
                "deviceId": device_id,
                "isInternalAlarm": "false",
                "status": "triggered",
            },
        )

    async def clear(
        self, device_id: str, alarm_ids: list[int], snooze_seconds: int = 0
    ) -> dict:
        """Clear (dismiss) alerts of the given alarm types for a device.

        With ``snooze_seconds`` of 0 the alerts are cleared and will be raised
        again the next time they occur; a positive value also mutes them for
        that long.
        """
        return await self._request(
            "post",
            f"{API_V2_BASE}/alerts/action",
            json={
                "deviceId": device_id,
                "alarmIds": alarm_ids,
                "snoozeSeconds": snooze_seconds,
            },
        )
