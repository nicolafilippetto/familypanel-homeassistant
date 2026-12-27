"""Family Panel: the same shopping list in Home Assistant (and Alexa) and on Family Panel."""

from __future__ import annotations

from homeassistant.const import CONF_TOKEN, Platform
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event

from .api import FamilyPanelClient
from .coordinator import FamilyPanelConfigEntry, ShoppingSync

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: FamilyPanelConfigEntry) -> bool:
    """Set up Family Panel from a config entry."""
    client = FamilyPanelClient(async_get_clientsession(hass), entry.data[CONF_TOKEN])
    sync = ShoppingSync(hass, entry, client)
    entry.runtime_data = sync

    @callback
    def list_changed(event: Event[EventStateChangedData]) -> None:
        # Fires for every change of the number of open items; the coordinator groups the calls.
        if sync.list_ready:
            hass.async_create_task(sync.async_request_refresh())

    entry.async_on_unload(
        async_track_state_change_event(hass, [sync.list_id], list_changed)
    )
    # After the listener, so that a change made meanwhile is not lost.
    await sync.async_config_entry_first_refresh()
    # Keeps the five-minute check going even if the sensor is disabled.
    entry.async_on_unload(sync.async_add_listener(lambda: None))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: FamilyPanelConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
