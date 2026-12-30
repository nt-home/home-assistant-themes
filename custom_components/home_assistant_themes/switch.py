"""Switch entities that show or hide the packaged dashboards."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ThemesConfigEntry
from .application.activity import async_record_changes
from .application.authorization import async_require_admin
from .application.issues import async_update_not_shown_issue
from .const import ATTR_DASHBOARD, CONF_DASHBOARDS, DOMAIN
from .domain.errors import DashboardPublishError
from .domain.models import Dashboard

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ThemesConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add one switch for each dashboard and remove the switches of dashboards that are no longer offered.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry.
        async_add_entities: Callback that registers the entities.
    """
    switches = [DashboardSwitch(entry, dashboard) for dashboard in entry.runtime_data.dashboards.dashboards]
    offered = {switch.unique_id for switch in switches}
    registry = er.async_get(hass)
    for registered in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registered.domain == "switch" and registered.unique_id not in offered:
            registry.async_remove(registered.entity_id)
    async_add_entities(switches)


class DashboardSwitch(SwitchEntity):
    """Show or hide one dashboard."""

    _attr_has_entity_name = True
    _attr_translation_key = ATTR_DASHBOARD
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, entry: ThemesConfigEntry, dashboard: Dashboard) -> None:
        """Create the entity.

        Args:
            entry: The config entry that owns the entity.
            dashboard: The dashboard the switch controls.
        """
        self._entry = entry
        self._manager = entry.runtime_data.dashboards
        self._dashboard_id = dashboard.dashboard_id
        self._attr_icon = dashboard.icon
        self._attr_translation_placeholders = {"title": dashboard.title}
        self._attr_unique_id = f"{entry.entry_id}_{ATTR_DASHBOARD}_{dashboard.dashboard_id}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, entry_type=DeviceEntryType.SERVICE, translation_key=DOMAIN
        )

    @property
    def is_on(self) -> bool:
        """Return whether the dashboard is shown."""
        return self._manager.is_published(self._dashboard_id)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Show the dashboard and remember it.

        Raises:
            HomeAssistantError: The address of the dashboard is already used.
        """
        await async_require_admin(self.hass, self._context, ATTR_DASHBOARD)
        try:
            self._manager.show(self._dashboard_id)
        except DashboardPublishError as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="dashboard_not_shown") from err
        self._async_store(enabled=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Hide the dashboard and remember it."""
        await async_require_admin(self.hass, self._context, ATTR_DASHBOARD)
        self._manager.hide(self._dashboard_id)
        self._async_store(enabled=False)

    @callback
    def _async_store(self, *, enabled: bool) -> None:
        """Save the choice, record the change and refresh the state and the Repairs issue."""
        stored = set(self._entry.options.get(CONF_DASHBOARDS, ())) - {self._dashboard_id}
        if enabled:
            stored.add(self._dashboard_id)
        self.hass.config_entries.async_update_entry(
            self._entry, options={**self._entry.options, CONF_DASHBOARDS: sorted(stored)}
        )
        async_update_not_shown_issue(
            self.hass,
            [
                dashboard
                for dashboard in self._manager.dashboards
                if dashboard.dashboard_id in stored and not self._manager.is_published(dashboard.dashboard_id)
            ],
        )
        async_record_changes(self.hass, self._entry.entry_id, None, self._manager, self._context)
        self.async_write_ha_state()
