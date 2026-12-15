"""Adapter for the Home Assistant ``frontend`` integration services."""

from __future__ import annotations

import asyncio

from homeassistant.components.frontend import DATA_DEFAULT_DARK_THEME, DATA_DEFAULT_THEME, DATA_THEMES
from homeassistant.components.frontend.storage import async_user_store
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from ..const import (
    ATTR_NAME,
    ATTR_NAME_DARK,
    FRONTEND_DOMAIN,
    SERVICE_RELOAD_THEMES,
    SERVICE_SET_THEME,
    SERVICE_TIMEOUT_SECONDS,
    THEME_NONE,
    USER_DATA_THEME,
    USER_THEME_FOLLOW_SERVER,
    USER_THEME_KEY,
)
from ..domain.errors import ThemeActivationError

__all__ = ["FrontendAdapter"]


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

    async def async_clear_user_themes(self) -> int:
        """Reset each user's profile theme so that the server default theme applies.

        The frontend prefers the theme saved in the user profile over the server default.
        Only the theme name is reset; the user's dark mode, primary and accent colours stay.

        Returns:
            The number of users whose saved theme changed.

        Raises:
            ThemeActivationError: A user's saved settings could not be written or timed out.
        """
        cleared = 0
        try:
            async with asyncio.timeout(SERVICE_TIMEOUT_SECONDS):
                for user in await self._hass.auth.async_get_users():
                    if not user.is_active or user.system_generated:
                        continue
                    store = await async_user_store(self._hass, user.id)
                    saved = store.data.get(USER_DATA_THEME)
                    settings = dict(saved) if isinstance(saved, dict) else {}
                    if settings.get(USER_THEME_KEY) == USER_THEME_FOLLOW_SERVER:
                        continue
                    await store.async_set_item(USER_DATA_THEME, {**settings, USER_THEME_KEY: USER_THEME_FOLLOW_SERVER})
                    cleared += 1
        except (HomeAssistantError, OSError, TimeoutError) as err:
            raise ThemeActivationError("user theme reset failed") from err
        return cleared

    async def _async_call(self, service: str, data: dict[str, str]) -> None:
        """Call a frontend service, blocking, with a timeout."""
        try:
            async with asyncio.timeout(SERVICE_TIMEOUT_SECONDS):
                await self._hass.services.async_call(FRONTEND_DOMAIN, service, data, blocking=True)
        except (HomeAssistantError, ValueError, TimeoutError) as err:
            raise ThemeActivationError(f"frontend.{service} failed") from err
