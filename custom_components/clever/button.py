"""Clever charging action buttons."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import CleverApi
from .const import DOMAIN

BUTTON_ACTIONS = (
    ("unboost", "Unboost", None),
    ("boost", "Boost", None),
    ("timebox-boost-60", "Timebox boost (60 min)", 60),
    ("timebox-boost-180", "Timebox boost (180 min)", 180),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up charging action buttons for discovered connectors."""
    entry_data = hass.data[DOMAIN][entry.entry_id]
    api: CleverApi = entry_data["api"]
    entities = [
        CleverChargingButton(api, connector, action, name, duration)
        for connector in _extract_connectors(entry_data["profiles"])
        for action, name, duration in BUTTON_ACTIONS
    ]
    async_add_entities(entities)


def _extract_connectors(profiles: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Extract unique charge point connectors from charging profiles."""
    connectors: dict[tuple[str, str], dict[str, str]] = {}
    for profile in profiles:
        filters = profile.get("filters")
        if not isinstance(filters, Mapping):
            continue
        locations = filters.get("locations", [])
        if not isinstance(locations, list):
            continue
        for location in locations:
            if not isinstance(location, Mapping):
                continue
            charge_points = location.get("chargePoints", [])
            if not isinstance(charge_points, list):
                continue
            for charge_point in charge_points:
                if not isinstance(charge_point, Mapping):
                    continue
                charge_point_id = charge_point.get("id")
                connector_id = charge_point.get("connectorId")
                if charge_point_id is None or connector_id is None:
                    continue
                key = (str(charge_point_id), str(connector_id))
                connectors[key] = {
                    "charge_point_id": key[0],
                    "connector_id": key[1],
                }
    return list(connectors.values())


class CleverChargingButton(ButtonEntity):
    """A Clever boost action for one charge point connector."""

    def __init__(
        self,
        api: CleverApi,
        connector: dict[str, str],
        action: str,
        name: str,
        duration_minutes: int | None,
    ) -> None:
        self._api = api
        self._charge_point_id = connector["charge_point_id"]
        self._connector_id = connector["connector_id"]
        self._action = action
        self._duration_minutes = duration_minutes
        self._attr_name = (
            f"{name} ({self._charge_point_id}/{self._connector_id})"
        )
        self._attr_unique_id = (
            f"{DOMAIN}_{self._charge_point_id}_{self._connector_id}_{action}"
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._charge_point_id)},
            name=f"Clever charge point {self._charge_point_id}",
            manufacturer="Clever",
            model="Charging point",
        )

    async def async_press(self) -> None:
        """Run this charging action."""
        if self._action == "unboost":
            await self._api.async_unboost(
                self._charge_point_id, self._connector_id
            )
        elif self._action == "boost":
            await self._api.async_boost(
                self._charge_point_id, self._connector_id
            )
        elif self._duration_minutes is not None:
            await self._api.async_timebox_boost(
                self._charge_point_id,
                self._connector_id,
                self._duration_minutes,
            )
