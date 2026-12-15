"""Adapter for the Home Assistant ``frontend`` integration services."""

from __future__ import annotations

import asyncio

from homeassistant.components.frontend import DATA_THEMES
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

    async def _async_call(self, service: str, data: dict[str, str]) -> None:
        """Call a frontend service, blocking, with a timeout."""
        try:
            async with asyncio.timeout(SERVICE_TIMEOUT_SECONDS):
                await self._hass.services.async_call(FRONTEND_DOMAIN, service, data, blocking=True)
        except (HomeAssistantError, ValueError, TimeoutError) as err:
            raise ThemeActivationError(f"frontend.{service} failed") from err
