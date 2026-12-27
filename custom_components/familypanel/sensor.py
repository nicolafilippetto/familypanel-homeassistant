"""When the two lists were last compared."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BASE_URL, DOMAIN
from .coordinator import FamilyPanelConfigEntry, ShoppingSync


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FamilyPanelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensor."""
    async_add_entities([LastSyncSensor(entry.runtime_data)])


class LastSyncSensor(CoordinatorEntity[ShoppingSync], SensorEntity):
    """Time of the last good sync."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_has_entity_name = True
    _attr_translation_key = "last_sync"

    def __init__(self, coordinator: ShoppingSync) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_last_sync"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Family Panel",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=f"{BASE_URL}/app/spesa",
        )

    @property
    def native_value(self) -> datetime | None:
        """Return the time of the last good sync."""
        return self.coordinator.data
