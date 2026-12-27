"""Keeps a Home Assistant to-do list equal to the Family Panel shopping list."""

from __future__ import annotations

import asyncio
from datetime import datetime
import logging
from typing import Any

from homeassistant.components.todo import DOMAIN as TODO_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import FamilyPanelAuthError, FamilyPanelClient, FamilyPanelError
from .const import CONF_LIST, DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type FamilyPanelConfigEntry = ConfigEntry[ShoppingSync]


class ShoppingSync(DataUpdateCoordinator[datetime | None]):
    """Send the list, then apply what Family Panel answers. Data: last good sync."""

    config_entry: FamilyPanelConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: FamilyPanelConfigEntry,
        client: FamilyPanelClient,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client
        self.list_id: str = entry.data[CONF_LIST]
        self._lock = asyncio.Lock()

    @property
    def list_ready(self) -> bool:
        """The list can be read: at startup it often takes a while."""
        state = self.hass.states.get(self.list_id)
        return state is not None and state.state not in (
            STATE_UNAVAILABLE,
            STATE_UNKNOWN,
        )

    async def _async_update_data(self) -> datetime | None:
        async with self._lock:
            return await self._async_sync()

    async def _async_sync(self) -> datetime | None:
        if not self.list_ready:
            return self.data
        try:
            todo = await self.client.async_sync(self.list_id, await self._async_items())
        except FamilyPanelAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except (FamilyPanelError, HomeAssistantError) as err:
            raise UpdateFailed(str(err)) from err

        for name in todo["aggiungi"]:
            await self._async_apply("add_item", {"item": name})
        for uid in todo["completa"]:
            await self._async_apply("update_item", {"item": uid, "status": "completed"})
        for uid in todo["togli"]:
            await self._async_apply("remove_item", {"item": [uid]})
        return dt_util.utcnow()

    async def _async_items(self) -> list[dict[str, str]]:
        response: Any = await self.hass.services.async_call(
            TODO_DOMAIN,
            "get_items",
            {
                ATTR_ENTITY_ID: self.list_id,
                "status": ["needs_action", "completed"],
            },
            blocking=True,
            return_response=True,
        )
        if not response or self.list_id not in response:
            raise UpdateFailed(f"{self.list_id} cannot be read")
        # Only what is needed leaves the house: no notes, no due dates.
        return [
            {
                "uid": item["uid"],
                "summary": item["summary"],
                "status": item.get("status", "needs_action"),
            }
            for item in response[self.list_id]["items"]
            if item.get("uid") and item.get("summary")
        ]

    async def _async_apply(self, action: str, data: dict[str, Any]) -> None:
        """One failed item must not stop the others: the next sync tries again."""
        try:
            await self.hass.services.async_call(
                TODO_DOMAIN,
                action,
                {ATTR_ENTITY_ID: self.list_id, **data},
                blocking=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("%s failed on %s: %s", action, self.list_id, err)
