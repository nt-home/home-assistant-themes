"""Describe theme and dashboard changes in Activity."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.logbook import LOGBOOK_ENTRY_ICON, LOGBOOK_ENTRY_MESSAGE, LOGBOOK_ENTRY_NAME
from homeassistant.core import Event, HomeAssistant, callback

from .const import (
    ATTR_THEME,
    ATTR_TITLE,
    ATTR_TYPE,
    DOMAIN,
    EVENT_INTERFACE_CHANGED,
    THEME_DEFAULT,
    TYPE_DASHBOARD_DISABLED,
    TYPE_DASHBOARD_ENABLED,
    TYPE_THEME_CHANGED,
)

_NAME = "Home Assistant Themes"
_DEFAULT_THEME_NAME = "Home Assistant default"


@callback
def async_describe_events(
    hass: HomeAssistant,
    async_describe_event: Callable[[str, str, Callable[[Event[Any]], dict[str, str]]], None],
) -> None:
    """Register the description of the integration event.

    Args:
        hass: The Home Assistant instance.
        async_describe_event: Function that registers a description.
    """
    async_describe_event(DOMAIN, EVENT_INTERFACE_CHANGED, _async_describe)


@callback
def _async_describe(event: Event[Any]) -> dict[str, str]:
    """Return name, message and icon of one change.

    An administrator can fire any event by hand, so missing and unknown data must not raise.
    """
    change_type = event.data.get(ATTR_TYPE)
    title = event.data.get(ATTR_TITLE)
    theme = event.data.get(ATTR_THEME)
    if change_type == TYPE_THEME_CHANGED:
        message = f"changed the theme to {_DEFAULT_THEME_NAME if theme == THEME_DEFAULT else theme}"
        icon = "mdi:palette-outline"
    elif change_type == TYPE_DASHBOARD_ENABLED:
        message, icon = f"enabled the dashboard {title}", "mdi:view-dashboard"
    elif change_type == TYPE_DASHBOARD_DISABLED:
        message, icon = f"disabled the dashboard {title}", "mdi:view-dashboard-outline"
    else:
        message, icon = "reported an unknown change", "mdi:help-circle-outline"
    return {LOGBOOK_ENTRY_NAME: _NAME, LOGBOOK_ENTRY_MESSAGE: message, LOGBOOK_ENTRY_ICON: icon}
