"""Define tests for alert-related endpoints."""

import json

import aiohttp
import pytest

from aioflo import async_get_api

from .common import TEST_DEVICE_ID, TEST_EMAIL_ADDRESS, TEST_PASSWORD, load_fixture


def _add_auth(aresponses, auth_success_response):
    aresponses.add(
        "api.meetflo.com",
        "/api/v1/users/auth",
        "post",
        aresponses.Response(text=json.dumps(auth_success_response), status=200),
    )


@pytest.mark.asyncio
async def test_get_triggered(aresponses, auth_success_response):
    """Test retrieving the triggered alerts for a device."""
    _add_auth(aresponses, auth_success_response)

    async def handler(request):
        assert request.query["deviceId"] == TEST_DEVICE_ID
        assert request.query["status"] == "triggered"
        assert request.query["isInternalAlarm"] == "false"
        return aresponses.Response(
            text=load_fixture("alerts_triggered_response.json"), status=200
        )

    aresponses.add(
        "api-gw.meetflo.com", "/api/v2/alerts", "get", handler, match_querystring=False
    )

    async with aiohttp.ClientSession() as session:
        api = await async_get_api(TEST_EMAIL_ADDRESS, TEST_PASSWORD, session=session)
        alerts = await api.alert.get_triggered(TEST_DEVICE_ID)

    assert alerts["total"] == 2
    assert alerts["items"][0]["alarm"] == {"id": 57, "severity": "warning"}
    assert alerts["items"][0]["displayTitle"] == "Pressure Over Recommended Max"


@pytest.mark.asyncio
async def test_clear(aresponses, auth_success_response):
    """Test clearing an alert without snoozing it."""
    _add_auth(aresponses, auth_success_response)

    async def handler(request):
        assert await request.json() == {
            "deviceId": TEST_DEVICE_ID,
            "alarmIds": [28],
            "snoozeSeconds": 0,
        }
        return aresponses.Response(
            text=load_fixture("alerts_action_response.json"), status=200
        )

    aresponses.add("api-gw.meetflo.com", "/api/v2/alerts/action", "post", handler)

    async with aiohttp.ClientSession() as session:
        api = await async_get_api(TEST_EMAIL_ADDRESS, TEST_PASSWORD, session=session)
        result = await api.alert.clear(TEST_DEVICE_ID, [28])

    assert result == {"cleared": 1}


@pytest.mark.asyncio
async def test_clear_with_snooze(aresponses, auth_success_response):
    """Test clearing several alerts and snoozing them."""
    _add_auth(aresponses, auth_success_response)

    async def handler(request):
        assert await request.json() == {
            "deviceId": TEST_DEVICE_ID,
            "alarmIds": [28, 57],
            "snoozeSeconds": 7200,
        }
        return aresponses.Response(
            text=load_fixture("alerts_action_response.json"), status=200
        )

    aresponses.add("api-gw.meetflo.com", "/api/v2/alerts/action", "post", handler)

    async with aiohttp.ClientSession() as session:
        api = await async_get_api(TEST_EMAIL_ADDRESS, TEST_PASSWORD, session=session)
        await api.alert.clear(TEST_DEVICE_ID, [28, 57], snooze_seconds=7200)
