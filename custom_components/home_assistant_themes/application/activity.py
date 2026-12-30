"""Record theme and dashboard changes: one log record and one event for each change.

The event feeds Activity (``logbook.py``) and the automation triggers (``trigger.py``).
"""

from __future__ import annotations

import logging
from collections.abc import Mapping

from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import Context, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.util.hass_dict import HassKey

from ..const import (
    ATTR_DASHBOARD,
    ATTR_PREVIOUS_THEME,
    ATTR_THEME,
    ATTR_TITLE,
    ATTR_TYPE,
    ATTR_URL_PATH,
    DOMAIN,
    EVENT_INTERFACE_CHANGED,
    THEME_DEFAULT,
    TYPE_DASHBOARD_DISABLED,
    TYPE_DASHBOARD_ENABLED,
    TYPE_THEME_CHANGED,
)
from ..domain.models import Dashboard, InterfaceState
from .dashboards import DashboardManager

__all__ = ["async_expect_first_setup", "async_record_changes", "async_record_removal"]

_LOGGER = logging.getLogger(__name__)
# Outlives a reload of the entry, so a change made in the options form is found by the setup that applies it.
_DATA_STATE: HassKey[InterfaceState] = HassKey(f"{DOMAIN}_interface_state")


@callback
def async_expect_first_setup(hass: HomeAssistant) -> None:
    """Start from the standard interface, so the choices of a new entry are recorded as changes.

    Args:
        hass: The Home Assistant instance.
    """
    hass.data[_DATA_STATE] = InterfaceState(theme=THEME_DEFAULT)


@callback
def async_record_changes(
    hass: HomeAssistant,
    entry_id: str,
    theme: str | None,
    manager: DashboardManager,
    context: Context | None = None,
    *,
    configured_theme: str = THEME_DEFAULT,
) -> None:
    """Compare the interface with the last known one and record every difference.

    The first call after a start only remembers the interface, because nothing changed.

    Args:
        hass: The Home Assistant instance.
        entry_id: Id of the config entry, used to find the device.
        theme: The theme that was applied, or None when the theme in use did not change.
        manager: The dashboards of the entry.
        context: Context of the entity call, or None for a change made in the settings.
        configured_theme: The stored theme, taken as the theme in use when the first call applied none.
    """
    previous = hass.data.get(_DATA_STATE)
    if theme is None:
        theme = previous.theme if previous is not None else configured_theme
    current = InterfaceState(theme=theme, dashboards=manager.published)
    hass.data[_DATA_STATE] = current
    if previous is None:
        return
    base = _device_data(hass, entry_id)
    if theme != previous.theme:
        _record(
            hass,
            {**base, ATTR_TYPE: TYPE_THEME_CHANGED, ATTR_THEME: theme, ATTR_PREVIOUS_THEME: previous.theme},
            f"theme changed to {theme}",
            context,
        )
    before = {dashboard.dashboard_id: dashboard for dashboard in previous.dashboards}
    after = {dashboard.dashboard_id: dashboard for dashboard in current.dashboards}
    for change_type, verb, changed in (
        (TYPE_DASHBOARD_DISABLED, "disabled", [before[key] for key in before if key not in after]),
        (TYPE_DASHBOARD_ENABLED, "enabled", [after[key] for key in after if key not in before]),
    ):
        for dashboard in changed:
            _record(
                hass,
                {**base, ATTR_TYPE: change_type, **_describe(dashboard, manager)},
                f"dashboard {dashboard.dashboard_id} {verb}",
                context,
            )


@callback
def async_record_removal(hass: HomeAssistant, entry_id: str, manager: DashboardManager) -> None:
    """Record that removing the integration restored the standard interface, then forget the state.

    Args:
        hass: The Home Assistant instance.
        entry_id: Id of the removed config entry.
        manager: A manager that publishes nothing any more.
    """
    async_record_changes(hass, entry_id, THEME_DEFAULT, manager)
    hass.data.pop(_DATA_STATE, None)


def _device_data(hass: HomeAssistant, entry_id: str) -> dict[str, str]:
    """Return the event data that attributes a change to the service device, if it still exists."""
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry_id)
    return {ATTR_DEVICE_ID: devices[0].id} if devices else {}


def _describe(dashboard: Dashboard, manager: DashboardManager) -> dict[str, str]:
    """Return the event data of a dashboard."""
    return {
        ATTR_DASHBOARD: dashboard.dashboard_id,
        ATTR_TITLE: dashboard.title,
        ATTR_URL_PATH: manager.url_path(dashboard),
    }


def _record(hass: HomeAssistant, data: Mapping[str, str], message: str, context: Context | None) -> None:
    """Write the audit record and fire the event of one change."""
    source = "settings"
    if context is not None:
        source = "system" if context.user_id is None else "user"
    _LOGGER.info("Audit: %s (source: %s)", message, source)
    hass.bus.async_fire(EVENT_INTERFACE_CHANGED, dict(data), context=context)
