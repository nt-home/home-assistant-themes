"""Adapter for the Home Assistant ``frontend`` integration services."""

from __future__ import annotations

import asyncio
from pathlib import Path

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, add_extra_js_url, remove_extra_js_url
from homeassistant.components.frontend.helpers import DATA_DEFAULT_DARK_THEME, DATA_DEFAULT_THEME, DATA_THEMES
from homeassistant.components.frontend.storage import async_user_store
from homeassistant.components.http.server import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.loader import async_get_integration

from ..const import (
    ATTR_NAME,
    ATTR_NAME_DARK,
    DATA_SCRIPT_PATHS,
    DOMAIN,
    FRONTEND_DOMAIN,
    SCRIPT_FILE_NAMES,
    SCRIPTS_DIR_NAME,
    SCRIPTS_URL,
    SERVICE_RELOAD_THEMES,
    SERVICE_SET_THEME,
    SERVICE_TIMEOUT_SECONDS,
    THEME_NONE,
    USER_DATA_THEME,
    USER_THEME_COLOR_KEYS,
    USER_THEME_KEY,
)
from ..domain.errors import ThemeActivationError

__all__ = ["FrontendAdapter"]

_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / SCRIPTS_DIR_NAME


class FrontendAdapter:
    """Publish themes through the documented ``frontend`` services."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Create the adapter.

        Args:
            hass: The Home Assistant instance.
        """
        self._hass = hass

    async def async_reload_themes(self) -> None:
        """Make the frontend re-read the theme files.

        Raises:
            ThemeActivationError: The frontend reload failed or timed out.
        """
        await self._async_call(SERVICE_RELOAD_THEMES, {})

    async def async_select_theme(self, name: str) -> None:
        """Set the server default theme and clear the dark override.

        Args:
            name: Theme name, or ``default`` for the standard theme.

        Raises:
            ThemeActivationError: The frontend refused the theme or timed out.
        """
        await self._async_call(SERVICE_SET_THEME, {ATTR_NAME: name, ATTR_NAME_DARK: THEME_NONE})

    def loaded_theme_names(self) -> frozenset[str]:
        """Return the theme names the frontend currently knows."""
        themes = self._hass.data.get(DATA_THEMES)
        return frozenset(themes or ())

    def is_server_theme(self, name: str) -> bool:
        """Return whether ``name`` is already the server default for light and dark mode."""
        return self._hass.data.get(DATA_DEFAULT_THEME) == name and self._hass.data.get(DATA_DEFAULT_DARK_THEME) is None

    async def async_sync_user_themes(self, name: str) -> int:
        """Show ``name`` as the profile theme of every user, as if each user had picked it.

        The frontend prefers the theme saved in the user profile over the server default, and the
        profile page shows that saved value. Writing the selected name keeps both in step. Like the
        profile picker, this drops the custom primary and accent colours; the user's dark mode stays.

        Args:
            name: Theme name, or ``default`` for the standard theme.

        Returns:
            The number of users whose saved profile theme changed.

        Raises:
            ThemeActivationError: A user's saved settings could not be written or timed out.
        """
        changed = 0
        try:
            async with asyncio.timeout(SERVICE_TIMEOUT_SECONDS):
                for user in await self._hass.auth.async_get_users():
                    if not user.is_active or user.system_generated:
                        continue
                    store = await async_user_store(self._hass, user.id)
                    saved = store.data.get(USER_DATA_THEME)
                    current = dict(saved) if isinstance(saved, dict) else {}
                    wanted = {k: v for k, v in current.items() if k not in USER_THEME_COLOR_KEYS}
                    wanted[USER_THEME_KEY] = name
                    if wanted == saved:
                        continue
                    await store.async_set_item(USER_DATA_THEME, wanted)
                    changed += 1
        except (HomeAssistantError, OSError, TimeoutError) as err:
            raise ThemeActivationError("user theme sync failed") from err
        return changed

    async def async_register_scripts(self) -> None:
        """Serve the frontend scripts and have the frontend load them as modules.

        One script copies the active theme into same-origin iframes (add-on panels, ``panel_iframe``), one adds the
        fonts and shapes of the theme to framed apps that use the same component library, and one applies the theme
        font to page text and charts; CSS variables alone reach none of them. The last one draws the Security
        dashboard and does nothing while that is switched off; it is always loaded, because an open page never loads
        a script that is added later. The URLs carry the version so a release is not shadowed by a cached copy.

        Raises:
            ThemeActivationError: The scripts could not be registered with the web server.
        """
        try:
            if not self._hass.data.get(DATA_SCRIPT_PATHS):
                await self._hass.http.async_register_static_paths(
                    [StaticPathConfig(SCRIPTS_URL + name, str(_SCRIPTS_DIR / name), True) for name in SCRIPT_FILE_NAMES]
                )
                self._hass.data[DATA_SCRIPT_PATHS] = True
            integration = await async_get_integration(self._hass, DOMAIN)
        except (AttributeError, RuntimeError, HomeAssistantError) as err:
            raise ThemeActivationError("frontend script registration failed") from err
        for name in SCRIPT_FILE_NAMES:
            add_extra_js_url(self._hass, f"{SCRIPTS_URL}{name}?v={integration.version}")

    def unregister_scripts(self) -> None:
        """Stop the frontend loading the scripts; the served files stay registered."""
        for url in tuple(self._hass.data[DATA_EXTRA_MODULE_URL].urls):
            if url.startswith(SCRIPTS_URL):
                remove_extra_js_url(self._hass, url)

    async def _async_call(self, service: str, data: dict[str, str]) -> None:
        """Call a frontend service, blocking, with a timeout."""
        try:
            async with asyncio.timeout(SERVICE_TIMEOUT_SECONDS):
                await self._hass.services.async_call(FRONTEND_DOMAIN, service, data, blocking=True)
        except (HomeAssistantError, ValueError, TimeoutError) as err:
            raise ThemeActivationError(f"frontend.{service} failed") from err
