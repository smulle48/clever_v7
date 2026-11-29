"""Clever intelligent charging switches."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .api import CleverApi
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up switches for discovered charge point connectors."""
    entry_data = hass.data[DOMAIN][entry.entry_id]
    api: CleverApi = entry_data["api"]
    entities = [
        CleverIntelligentChargingSwitch(api, connector)
        for connector in _extract_connectors(entry_data["profiles"])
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


class CleverIntelligentChargingSwitch(RestoreEntity, SwitchEntity):
    """Switch for Intelligent charging on a Clever connector."""

    _attr_assumed_state = True

    def __init__(
        self, api: CleverApi, connector: dict[str, str]
    ) -> None:
        self._api = api
        self._charge_point_id = connector["charge_point_id"]
        self._connector_id = connector["connector_id"]
        self._is_on = False
        self._attr_name = (
            f"Intelligent charging "
            f"({self._charge_point_id}/{self._connector_id})"
        )
        self._attr_unique_id = (
            f"{DOMAIN}_{self._charge_point_id}_{self._connector_id}"
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._charge_point_id)},
            name=f"Clever charge point {self._charge_point_id}",
            manufacturer="Clever",
            model="Charging point",
        )

    @property
    def is_on(self) -> bool:
        """Return the last state requested through Home Assistant."""
        return self._is_on

    async def async_added_to_hass(self) -> None:
        """Restore the last requested state after a Home Assistant restart."""
        await super().async_added_to_hass()
        if (last_state := await self.async_get_last_state()) is not None:
            self._is_on = last_state.state == "on"

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable Intelligent charging."""
        await self._api.async_set_boost(
            self._charge_point_id, self._connector_id, True
        )
        self._is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable Intelligent charging."""
        await self._api.async_set_boost(
            self._charge_point_id, self._connector_id, False
        )
        self._is_on = False
        self.async_write_ha_state()
