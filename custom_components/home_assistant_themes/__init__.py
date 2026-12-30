"""Home Assistant Themes: install and select pre-defined themes and show optional dashboards."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError, ConfigEntryNotReady

from .application.activity import async_record_changes, async_record_removal
from .application.factory import create_dashboard_manager, create_manager
from .application.issues import async_update_not_loaded_issue, async_update_not_shown_issue
from .application.manager import ThemeManager
from .application.runtime import ThemesRuntimeData
from .const import CONF_DASHBOARDS, CONF_THEME, DOMAIN, THEME_DEFAULT
from .domain.errors import ThemeActivationError, ThemeStorageError, ThemeValidationError

__all__ = [
    "ThemesConfigEntry",
    "async_migrate_entry",
    "async_remove_entry",
    "async_setup_entry",
    "async_unload_entry",
]

_LOGGER = logging.getLogger(__name__)
PLATFORMS: list[Platform] = [Platform.SELECT, Platform.SWITCH]

type ThemesConfigEntry = ConfigEntry[ThemesRuntimeData]


async def async_migrate_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> bool:
    """Add the dashboard choice, with every dashboard off, to an entry of version 1.10.0 or earlier.

    Home Assistant refuses an entry with a higher major version before it calls this function.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry to migrate.

    Returns:
        True when this version can use the entry.
    """
    if entry.minor_version < 1:
        hass.config_entries.async_update_entry(
            entry, options={CONF_DASHBOARDS: [], **entry.options}, version=1, minor_version=1
        )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> bool:
    """Install the packaged themes, apply the chosen theme and show the enabled dashboards.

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
    theme = None if missing else await _async_apply_selection(hass, manager, entry)
    dashboards = create_dashboard_manager(hass)
    await dashboards.async_load()
    entry.async_on_unload(dashboards.hide_all)
    async_update_not_shown_issue(hass, dashboards.show_enabled(entry.options.get(CONF_DASHBOARDS, ())))
    entry.runtime_data = ThemesRuntimeData(themes=manager, dashboards=dashboards)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_record_changes(
        hass, entry.entry_id, theme, dashboards, configured_theme=entry.options.get(CONF_THEME, THEME_DEFAULT)
    )
    return True


async def _async_apply_selection(hass: HomeAssistant, manager: ThemeManager, entry: ThemesConfigEntry) -> str:
    """Apply the stored theme, or the standard theme if it vanished, and return the applied one."""
    theme: str = entry.options.get(CONF_THEME, THEME_DEFAULT)
    if theme not in manager.choices:
        _LOGGER.warning("Stored theme is no longer shipped, using the standard theme")
        theme = THEME_DEFAULT
    try:
        # A restart re-applies the stored theme; keep profile choices made since then.
        keep_user_themes = not hass.is_running or manager.is_server_theme(theme)
        await manager.async_select(theme, keep_user_themes=keep_user_themes)
    except ThemeActivationError as err:
        raise ConfigEntryNotReady(translation_domain=DOMAIN, translation_key="select_failed") from err
    return theme


async def async_unload_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> bool:
    """Unload the platforms; the installed theme files stay in place, the scripts and dashboards go with the entry.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry.

    Returns:
        True when every platform unloaded.
    """
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ThemesConfigEntry) -> None:
    """Delete the installed theme files, reload the frontend and record the return to the standard interface.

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
    async_update_not_shown_issue(hass, ())
    dashboards = create_dashboard_manager(hass)
    await dashboards.async_load()
    # Usually nothing is left to hide, but a failed unload keeps the dashboards.
    dashboards.hide_all()
    async_record_removal(hass, entry.entry_id, dashboards)
