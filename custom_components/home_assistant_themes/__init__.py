"""Home Assistant Themes: install and select pre-defined themes, and offer optional dashboards."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError, ConfigEntryNotReady

from .application.factory import create_manager, create_security_dashboard
from .application.issues import async_update_not_loaded_issue
from .application.manager import ThemeManager
from .const import CONF_SECURITY_DASHBOARD, CONF_SECURITY_LABELS, CONF_THEME, DOMAIN, THEME_DEFAULT
from .domain.errors import DashboardError, ThemeActivationError, ThemeStorageError, ThemeValidationError

__all__ = ["ThemesConfigEntry", "async_remove_entry", "async_setup_entry", "async_unload_entry"]

_LOGGER = logging.getLogger(__name__)
PLATFORMS: list[Platform] = [Platform.SELECT]

type ThemesConfigEntry = ConfigEntry[ThemeManager]


async def async_setup_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> bool:
    """Install the packaged themes, reload the frontend and apply the chosen theme.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry.

    Returns:
        True when the entry is set up.

    Raises:
        ConfigEntryError: A packaged theme file is invalid.
        ConfigEntryNotReady: The themes folder cannot be written or the frontend failed.
    """
    manager = create_manager(hass)
    try:
        missing = await manager.async_install()
    except ThemeValidationError as err:
        raise ConfigEntryError(translation_domain=DOMAIN, translation_key="invalid_theme_pack") from err
    except (ThemeStorageError, ThemeActivationError) as err:
        raise ConfigEntryNotReady(translation_domain=DOMAIN, translation_key="install_failed") from err
    async_update_not_loaded_issue(hass, len(missing))
    try:
        await manager.async_enable_scripts()
    except ThemeActivationError:
        _LOGGER.warning(
            "Add-on pages, dialog titles and chart text will not follow the theme: the scripts failed to register"
        )
    else:
        # Runs after a successful unload or a failed setup, never after a failed unload (CI-016).
        entry.async_on_unload(manager.disable_scripts)
    if entry.options.get(CONF_SECURITY_DASHBOARD, False):
        _show_security_dashboard(hass, entry)
    if not missing:
        await _async_apply_selection(hass, manager, entry)
    entry.runtime_data = manager
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


def _show_security_dashboard(hass: HomeAssistant, entry: ThemesConfigEntry) -> None:
    """Show the Security dashboard until the entry unloads; the themes also work without it."""
    dashboard = create_security_dashboard(hass)
    try:
        dashboard.show(tuple(entry.options.get(CONF_SECURITY_LABELS, ())))
    except DashboardError as err:
        _LOGGER.warning("The Security dashboard could not be added: %s", err)
        return
    entry.async_on_unload(dashboard.hide)


async def _async_apply_selection(hass: HomeAssistant, manager: ThemeManager, entry: ThemesConfigEntry) -> None:
    """Apply the stored theme, falling back to the standard theme if it vanished."""
    theme = entry.options.get(CONF_THEME, THEME_DEFAULT)
    if theme not in manager.choices:
        _LOGGER.warning("Stored theme is no longer shipped, using the standard theme")
        theme = THEME_DEFAULT
    try:
        # A restart re-applies the stored theme; keep profile choices made since then.
        keep_user_themes = not hass.is_running or manager.is_server_theme(theme)
        await manager.async_select(theme, keep_user_themes=keep_user_themes)
    except ThemeActivationError as err:
        raise ConfigEntryNotReady(translation_domain=DOMAIN, translation_key="select_failed") from err


async def async_unload_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> bool:
    """Unload the platforms; the installed theme files stay in place and the bridge goes with the entry.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry.

    Returns:
        True when every platform unloaded.
    """
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> None:
    """Delete the installed theme files and reload the frontend.

    Args:
        hass: The Home Assistant instance.
        entry: The removed config entry.
    """
    manager = create_manager(hass)
    try:
        await manager.async_uninstall()
    except ThemeStorageError, ThemeActivationError:
        _LOGGER.warning("Theme files could not be fully removed, delete the %s folder by hand", DOMAIN)
    async_update_not_loaded_issue(hass, 0)
