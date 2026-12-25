"""Adapter that publishes the Security dashboard through the Home Assistant dashboards."""

from __future__ import annotations

from typing import Any, Final, override

from homeassistant.components.frontend import (
    async_panel_exists,
    async_register_built_in_panel,
    async_remove_panel,
)
from homeassistant.components.lovelace.const import (
    CONF_REQUIRE_ADMIN,
    CONF_SHOW_IN_SIDEBAR,
    CONF_TITLE,
    LOVELACE_DATA,
    MODE_YAML,
)
from homeassistant.components.lovelace.const import DOMAIN as LOVELACE_DOMAIN
from homeassistant.components.lovelace.dashboard import LovelaceConfig
from homeassistant.const import CONF_ICON, CONF_MODE
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.json import cached_json_fragment, json_fragment

from ..const import (
    DATA_SCRIPT_PATHS,
    SECURITY_DASHBOARD_ICON,
    SECURITY_DASHBOARD_PANEL_TITLE,
    SECURITY_DASHBOARD_STRATEGY,
    SECURITY_DASHBOARD_TITLE,
    SECURITY_DASHBOARD_URL_PATH,
)
from ..domain.errors import DashboardError

__all__ = ["SecurityDashboardAdapter"]

# The entry of the dashboard in the list under Settings, Dashboards.
_LIST_ENTRY: Final = {
    CONF_TITLE: SECURITY_DASHBOARD_TITLE,
    CONF_ICON: SECURITY_DASHBOARD_ICON,
    CONF_MODE: MODE_YAML,
    CONF_REQUIRE_ADMIN: False,
    CONF_SHOW_IN_SIDEBAR: True,
}


class _GeneratedDashboard(LovelaceConfig):
    """A read-only dashboard of one view, which the frontend generates from the entities it finds."""

    def __init__(self, hass: HomeAssistant, labels: tuple[str, ...]) -> None:
        """Create the dashboard.

        Args:
            hass: The Home Assistant instance.
            labels: Ids of the labels whose entities the dashboard also shows.
        """
        super().__init__(hass, SECURITY_DASHBOARD_URL_PATH, _LIST_ENTRY)
        self._content: dict[str, Any] = {
            "views": [{"strategy": {"type": SECURITY_DASHBOARD_STRATEGY, "labels": list(labels)}}]
        }

    @property
    @override
    def mode(self) -> str:
        """Return the mode that tells the frontend not to offer its dashboard editor."""
        return MODE_YAML

    @override
    async def async_get_info(self) -> dict[str, Any]:
        """Return the mode and the number of views."""
        return {"mode": self.mode, "views": len(self._content["views"])}

    @override
    async def async_load(self, force: bool) -> dict[str, Any]:
        """Return the dashboard configuration."""
        return self._content

    @override
    async def async_json(self, force: bool) -> json_fragment:
        """Return the dashboard configuration as JSON."""
        return cached_json_fragment(self._content)

    @callback
    def async_notify_open_pages(self) -> None:
        """Have the pages that show the dashboard read its configuration again."""
        self._config_updated()


class SecurityDashboardAdapter:
    """Add and remove the Security dashboard and its sidebar entry."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Create the adapter.

        Args:
            hass: The Home Assistant instance.
        """
        self._hass = hass

    @callback
    def show(self, labels: tuple[str, ...]) -> None:
        """Add the dashboard to the sidebar.

        Args:
            labels: Ids of the labels whose entities the dashboard also shows.

        Raises:
            DashboardError: The script is not served, or another dashboard uses the address.
        """
        if not self._hass.data.get(DATA_SCRIPT_PATHS):
            raise DashboardError("dashboard script is not served")
        if async_panel_exists(self._hass, SECURITY_DASHBOARD_URL_PATH):
            raise DashboardError("dashboard address is already in use")
        dashboard = _GeneratedDashboard(self._hass, labels)
        self._hass.data[LOVELACE_DATA].dashboards[SECURITY_DASHBOARD_URL_PATH] = dashboard
        async_register_built_in_panel(
            self._hass,
            LOVELACE_DOMAIN,
            sidebar_title=SECURITY_DASHBOARD_PANEL_TITLE,
            sidebar_icon=SECURITY_DASHBOARD_ICON,
            frontend_url_path=SECURITY_DASHBOARD_URL_PATH,
            config={CONF_MODE: MODE_YAML},
        )
        dashboard.async_notify_open_pages()

    @callback
    def hide(self) -> None:
        """Remove the dashboard; what users chose for it in their sidebar settings is kept."""
        async_remove_panel(self._hass, SECURITY_DASHBOARD_URL_PATH, warn_if_unknown=False)
        self._hass.data[LOVELACE_DATA].dashboards.pop(SECURITY_DASHBOARD_URL_PATH, None)
