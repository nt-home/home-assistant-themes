"""Build the concrete adapters, the manager and the dashboard (the only place that does so)."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant

from ..const import DOMAIN, PACKAGED_THEMES_DIR_NAME, THEMES_DIR_NAME
from ..domain.ports import DashboardPort
from ..infrastructure.catalog import PackagedThemeCatalog
from ..infrastructure.dashboard import SecurityDashboardAdapter
from ..infrastructure.frontend import FrontendAdapter
from ..infrastructure.store import DirectoryThemeStore
from .manager import ThemeManager

__all__ = ["create_manager", "create_security_dashboard"]


def create_manager(hass: HomeAssistant) -> ThemeManager:
    """Create the manager wired to the packaged themes and the config folder.

    Args:
        hass: The Home Assistant instance.

    Returns:
        A manager that has not read any file yet.
    """
    packaged = Path(__file__).parent.parent / PACKAGED_THEMES_DIR_NAME
    target = Path(hass.config.path(THEMES_DIR_NAME, DOMAIN))
    return ThemeManager(
        PackagedThemeCatalog(packaged),
        DirectoryThemeStore(target),
        FrontendAdapter(hass),
        hass.async_add_executor_job,
    )


def create_security_dashboard(hass: HomeAssistant) -> DashboardPort:
    """Create the optional Security dashboard, which stays hidden until it is shown.

    Args:
        hass: The Home Assistant instance.

    Returns:
        The dashboard.
    """
    return SecurityDashboardAdapter(hass)
