"""Select entity that shows and changes the active theme."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ThemesConfigEntry
from .application.activity import async_record_changes
from .application.authorization import async_require_admin
from .application.manager import ThemeManager
from .const import CONF_THEME, DOMAIN, THEME_DEFAULT
from .domain.errors import ThemeError

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ThemesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the theme select entity.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry.
        async_add_entities: Callback that registers the entities.
    """
    async_add_entities([ThemeSelect(entry)])


class ThemeSelect(SelectEntity):
    """Pick the server default theme from the shipped themes."""

    _attr_has_entity_name = True
    _attr_translation_key = CONF_THEME

    def __init__(self, entry: ThemesConfigEntry) -> None:
        """Create the entity.

        Args:
            entry: The config entry that owns the entity.
        """
        self._entry = entry
        self._manager: ThemeManager = entry.runtime_data.themes
        self._dashboards = entry.runtime_data.dashboards
        self._attr_unique_id = f"{entry.entry_id}_{CONF_THEME}"
        self._attr_options = list(self._manager.choices)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, entry_type=DeviceEntryType.SERVICE, translation_key=DOMAIN
        )

    @property
    def current_option(self) -> str:
        """Return the stored theme, or the standard theme if it is no longer offered."""
        stored = self._entry.options.get(CONF_THEME, THEME_DEFAULT)
        return stored if stored in self._manager.choices else THEME_DEFAULT

    async def async_select_option(self, option: str) -> None:
        """Apply a theme and remember it.

        Args:
            option: ``default`` or a shipped theme name.

        Raises:
            HomeAssistantError: The theme cannot be applied.
        """
        await async_require_admin(self.hass, self._context, CONF_THEME)
        try:
            await self._manager.async_select(option)
        except ThemeError as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="select_failed") from err
        self.hass.config_entries.async_update_entry(self._entry, options={**self._entry.options, CONF_THEME: option})
        # The entry may have been unloaded meanwhile; the next setup then records the stored theme.
        if self._entry.state is ConfigEntryState.LOADED:
            async_record_changes(self.hass, self._entry.entry_id, option, self._dashboards, self._context)
        self.async_write_ha_state()
