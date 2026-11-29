"""HTTP client for the Clever mobile-app backend."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Mapping
from typing import Any
from urllib.parse import quote, urlsplit

import aiohttp
from homeassistant.exceptions import HomeAssistantError

from .const import (
    BACKEND_API_KEY,
    FIREBASE_API_KEY,
    FIREBASE_REQUEST_HEADERS,
    REQUEST_HEADERS,
)
from .urls import (
    CHARGING_PROFILES_URL,
    FIREBASE_REFRESH_URL,
    FIREBASE_SIGN_IN_URL,
    SMART_CHARGING_BOOST_URL,
    SMART_CHARGING_TIMEBOX_BOOST_URL,
    SMART_CHARGING_UNBOOST_URL,
)


class CleverApiError(HomeAssistantError):
    """Raised when a Clever or Firebase API request fails."""

    def __init__(self, message: str, *, status: int | None = None) -> None:
        """Initialize the API error."""
        super().__init__(message)
        self.status = status


class CleverApi:
    """Small async client for authentication and charging-profile actions."""

    def __init__(
        self, session: aiohttp.ClientSession, credentials: Mapping[str, str]
    ) -> None:
        self._session = session
        self._email = credentials["email"]
        self._password = credentials["password"]
        self._firebase_api_key = FIREBASE_API_KEY
        self._id_token: str | None = None
        self._refresh_token: str | None = None
        self._expires_at = 0.0
        self._auth_lock = asyncio.Lock()

    async def async_get_profiles(self) -> list[dict[str, Any]]:
        """Fetch charging profiles used to discover charge point connectors."""
        response = await self._async_backend_request("GET", CHARGING_PROFILES_URL)
        data = response.get("data")
        if (
            response.get("status") is not True
            or not isinstance(data, list)
            or not all(isinstance(profile, dict) for profile in data)
        ):
            raise CleverApiError(
                "Clever returned an invalid charging profiles response"
            )
        return data

    async def async_boost(
        self, charge_point_id: str, connector_id: str
    ) -> None:
        """Trigger an indefinite boost."""
        url = SMART_CHARGING_BOOST_URL.format(
            charge_point_id=quote(charge_point_id, safe=""),
            connector_id=quote(connector_id, safe=""),
        )
        await self._async_post_action(url)

    async def async_unboost(
        self, charge_point_id: str, connector_id: str
    ) -> None:
        """Stop the current boost."""
        url = SMART_CHARGING_UNBOOST_URL.format(
            charge_point_id=quote(charge_point_id, safe=""),
            connector_id=quote(connector_id, safe=""),
        )
        await self._async_post_action(url)

    async def async_timebox_boost(
        self, charge_point_id: str, connector_id: str, duration_minutes: int
    ) -> None:
        """Trigger a boost for 60 or 180 minutes."""
        if duration_minutes not in (60, 180):
            raise ValueError("Boost duration must be 60 or 180 minutes")
        url = SMART_CHARGING_TIMEBOX_BOOST_URL.format(
            charge_point_id=quote(charge_point_id, safe=""),
            connector_id=quote(connector_id, safe=""),
            duration_in_minutes=duration_minutes,
        )
        await self._async_post_action(url)

    async def _async_post_action(self, url: str) -> None:
        """POST a charging action and require the backend's accepted response."""
        response = await self._async_backend_request("POST", url)
        if response.get("status") is not True or response.get("data") != "Accepted":
            raise CleverApiError("Clever did not accept the charging action")

    async def _async_backend_request(self, method: str, url: str) -> dict[str, Any]:
        """Send an authenticated request to the Clever backend."""
        headers = {
            **REQUEST_HEADERS,
            "authorization": f"Bearer {await self._async_get_id_token()}",
            "x-api-key": BACKEND_API_KEY,
        }
        return await self._async_json_request(
            method, url, headers=headers
        )

    async def _async_get_id_token(self) -> str:
        """Return a valid Firebase ID token, refreshing or signing in as needed."""
        async with self._auth_lock:
            if self._id_token is not None and time.monotonic() < self._expires_at:
                return self._id_token

            if self._refresh_token is not None:
                try:
                    await self._async_refresh_id_token()
                except CleverApiError as err:
                    if err.status not in (400, 401):
                        raise
                    self._refresh_token = None

            if self._id_token is None or time.monotonic() >= self._expires_at:
                await self._async_sign_in()

            if self._id_token is None:
                raise CleverApiError(
                    "Firebase authentication did not return an ID token"
                )
            return self._id_token

    async def _async_sign_in(self) -> None:
        """Sign in with the configured Firebase email and password."""
        response = await self._async_json_request(
            "POST",
            FIREBASE_SIGN_IN_URL.format(
                api_key=quote(self._firebase_api_key, safe="")
            ),
            headers=FIREBASE_REQUEST_HEADERS,
            json={
                "email": self._email,
                "password": self._password,
                "returnSecureToken": True,
                "clientType": "CLIENT_TYPE_IOS",
            },
        )
        self._set_tokens(
            response.get("idToken"),
            response.get("refreshToken"),
            response.get("expiresIn"),
        )

    async def _async_refresh_id_token(self) -> None:
        """Refresh an expired Firebase ID token."""
        if self._refresh_token is None:
            raise CleverApiError("No Firebase refresh token is available")
        response = await self._async_json_request(
            "POST",
            FIREBASE_REFRESH_URL.format(
                api_key=quote(self._firebase_api_key, safe="")
            ),
            headers=FIREBASE_REQUEST_HEADERS,
            data={
                "grant_type": "refresh_token",
                "refresh_token": self._refresh_token,
            },
        )
        self._set_tokens(
            response.get("id_token"),
            response.get("refresh_token"),
            response.get("expires_in"),
        )

    def _set_tokens(
        self, id_token: Any, refresh_token: Any, expires_in: Any
    ) -> None:
        """Validate and retain Firebase tokens."""
        if not isinstance(id_token, str) or not isinstance(refresh_token, str):
            raise CleverApiError("Firebase returned an invalid token response")
        try:
            expires_in_seconds = int(expires_in)
        except (TypeError, ValueError) as err:
            raise CleverApiError("Firebase returned an invalid token expiry") from err
        self._id_token = id_token
        self._refresh_token = refresh_token
        self._expires_at = time.monotonic() + max(expires_in_seconds - 60, 0)

    async def _async_json_request(
        self,
        method: str,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        params: Mapping[str, str] | None = None,
        json: dict[str, Any] | None = None,
        data: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make a JSON request and convert network or response errors."""
        try:
            async with self._session.request(
                method,
                url,
                headers=headers,
                params=params,
                json=json,
                data=data,
            ) as response:
                if response.status >= 400:
                    error_code = None
                    try:
                        error_response = await response.json(content_type=None)
                    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
                        error_response = None
                    if isinstance(error_response, dict):
                        error = error_response.get("error")
                        if isinstance(error, dict):
                            candidate = error.get("message")
                            if (
                                isinstance(candidate, str)
                                and candidate.isascii()
                                and candidate.replace("_", "").isalnum()
                                and candidate == candidate.upper()
                            ):
                                error_code = candidate
                    host = urlsplit(url).hostname or "API"
                    detail = f" ({error_code})" if error_code else ""
                    raise CleverApiError(
                        f"{host} returned HTTP {response.status}{detail}",
                        status=response.status,
                    )
                result = await response.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise CleverApiError("Unable to connect to the Clever or Firebase API") from err
        except (ValueError, TypeError) as err:
            raise CleverApiError("API returned an invalid JSON response") from err

        if not isinstance(result, dict):
            raise CleverApiError("API returned an unexpected response")
        return result
