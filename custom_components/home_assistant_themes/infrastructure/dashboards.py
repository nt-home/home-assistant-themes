"""Adapter that publishes dashboards through the Home Assistant ``lovelace`` integration.

Home Assistant offers no public function for this, so every use of its internals stays in this file (D23).
"""

from __future__ import annotations

from typing import Any, override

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

from ..const import DASHBOARD_URL_PREFIX
from ..domain.errors import DashboardPublishError
from ..domain.models import Dashboard

__all__ = ["LovelaceDashboardPublisher"]


class _PackagedDashboard(LovelaceConfig):
    """A read-only dashboard whose configuration is held in memory."""

    def __init__(self, hass: HomeAssistant, url_path: str, dashboard: Dashboard) -> None:
        """Create the dashboard.

        Args:
            hass: The Home Assistant instance.
            url_path: Address of the dashboard.
            dashboard: The validated definition.
        """
        super().__init__(
            hass,
            url_path,
            {
                CONF_TITLE: dashboard.title,
                CONF_ICON: dashboard.icon,
                CONF_MODE: MODE_YAML,
                CONF_REQUIRE_ADMIN: dashboard.require_admin,
                CONF_SHOW_IN_SIDEBAR: dashboard.show_in_sidebar,
            },
        )
        self._content = dict(dashboard.config)

    @property
    @override
    def mode(self) -> str:
        """Return the mode that tells the frontend not to offer its dashboard editor."""
        return MODE_YAML

    @override
    async def async_get_info(self) -> dict[str, Any]:
        """Return the mode and the number of views."""
        return {CONF_MODE: self.mode, "views": len(self._content.get("views", ()))}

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
        """Have pages that show the dashboard read its configuration again."""
        self._config_updated()


class LovelaceDashboardPublisher:
    """Add dashboards to and remove them from the running Home Assistant."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Create the publisher.

        Args:
            hass: The Home Assistant instance.
        """
        self._hass = hass

    @staticmethod
    def url_path(dashboard: Dashboard) -> str:
        """Return the address of a dashboard."""
        return DASHBOARD_URL_PREFIX + dashboard.dashboard_id.replace("_", "-")

    def is_published(self, dashboard: Dashboard) -> bool:
        """Return whether this integration currently publishes the dashboard."""
        data = self._hass.data.get(LOVELACE_DATA)
        return data is not None and isinstance(data.dashboards.get(self.url_path(dashboard)), _PackagedDashboard)

    @callback
    def publish(self, dashboard: Dashboard) -> None:
        """Make the dashboard available.

        Args:
            dashboard: The dashboard to show.

        Raises:
            DashboardPublishError: Another dashboard or panel uses the address, or dashboards are not available.
        """
        url_path = self.url_path(dashboard)
        data = self._hass.data.get(LOVELACE_DATA)
        if data is None:
            raise DashboardPublishError("dashboards are not available")
        if url_path in data.dashboards or async_panel_exists(self._hass, url_path):
            raise DashboardPublishError("dashboard address is already used")
        packaged = _PackagedDashboard(self._hass, url_path, dashboard)
        async_register_built_in_panel(
            self._hass,
            LOVELACE_DOMAIN,
            sidebar_title=dashboard.title,
            sidebar_icon=dashboard.icon,
            frontend_url_path=url_path,
            config={CONF_MODE: MODE_YAML},
            require_admin=dashboard.require_admin,
            show_in_sidebar=dashboard.show_in_sidebar,
        )
        data.dashboards[url_path] = packaged
        packaged.async_notify_open_pages()

    @callback
    def withdraw(self, dashboard: Dashboard) -> None:
        """Remove the dashboard; one that this integration does not publish stays untouched.

        Args:
            dashboard: The dashboard to hide.
        """
        if not self.is_published(dashboard):
            return
        url_path = self.url_path(dashboard)
        async_remove_panel(self._hass, url_path, warn_if_unknown=False)
        del self._hass.data[LOVELACE_DATA].dashboards[url_path]
