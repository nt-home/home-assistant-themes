"""Build the concrete adapters and the managers (the only place that does so)."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant

from ..const import DOMAIN, PACKAGED_DASHBOARDS_DIR_NAME, PACKAGED_THEMES_DIR_NAME, THEMES_DIR_NAME
from ..infrastructure.catalog import PackagedThemeCatalog
from ..infrastructure.dashboard_catalog import PackagedDashboardCatalog
from ..infrastructure.dashboards import LovelaceDashboardPublisher
from ..infrastructure.frontend import FrontendAdapter
from ..infrastructure.store import DirectoryThemeStore
from .dashboards import DashboardManager
from .manager import ThemeManager

__all__ = ["create_dashboard_manager", "create_manager"]

_PACKAGE_DIR = Path(__file__).parent.parent


def create_manager(hass: HomeAssistant) -> ThemeManager:
    """Create the manager wired to the packaged themes and the config folder.

    Args:
        hass: The Home Assistant instance.

    Returns:
        A manager that has not read any file yet.
    """
    target = Path(hass.config.path(THEMES_DIR_NAME, DOMAIN))
    return ThemeManager(
        PackagedThemeCatalog(_PACKAGE_DIR / PACKAGED_THEMES_DIR_NAME),
        DirectoryThemeStore(target),
        FrontendAdapter(hass),
        hass.async_add_executor_job,
    )


def create_dashboard_manager(hass: HomeAssistant) -> DashboardManager:
    """Create the manager wired to the packaged dashboards and the Home Assistant dashboards.

    Args:
        hass: The Home Assistant instance.

    Returns:
        A manager that has not read any file yet.
    """
    return DashboardManager(
        PackagedDashboardCatalog(_PACKAGE_DIR / PACKAGED_DASHBOARDS_DIR_NAME),
        LovelaceDashboardPublisher(hass),
        hass.async_add_executor_job,
    )
