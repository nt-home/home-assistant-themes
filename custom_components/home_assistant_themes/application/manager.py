"""Use cases: install, select and remove the theme packs."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from ..const import THEME_DEFAULT
from ..domain.errors import ThemeActivationError, ThemeSelectionError
from ..domain.models import ThemePack
from ..domain.ports import FrontendPort, ThemeCatalog, ThemeStore

__all__ = ["ThemeManager"]

_LOGGER = logging.getLogger(__name__)


class ThemeManager:
    """Coordinate the catalog, the theme folder and the frontend."""

    def __init__(
        self,
        catalog: ThemeCatalog,
        store: ThemeStore,
        frontend: FrontendPort,
        run_blocking: Callable[..., Awaitable[Any]],
    ) -> None:
        """Create the manager.

        Args:
            catalog: Source of the packaged packs.
            store: Destination folder owned by the integration.
            frontend: Frontend operations.
            run_blocking: Coroutine function running a blocking callable off the event loop.
        """
        self._catalog = catalog
        self._store = store
        self._frontend = frontend
        self._run_blocking = run_blocking
        self._packs: tuple[ThemePack, ...] = ()

    @property
    def packs(self) -> tuple[ThemePack, ...]:
        """Return the packs loaded by the last install."""
        return self._packs

    @property
    def theme_names(self) -> tuple[str, ...]:
        """Return every theme name offered, in pack order."""
        return tuple(name for pack in self._packs for name in pack.theme_names)

    @property
    def choices(self) -> tuple[str, ...]:
        """Return the selectable values: the standard theme, then the shipped themes."""
        return (THEME_DEFAULT, *self.theme_names)

    async def async_load(self) -> tuple[ThemePack, ...]:
        """Read and validate the packaged packs without touching the themes folder.

        Returns:
            The validated packs.
        """
        self._packs = await self._run_blocking(self._catalog.list_packs)
        return self._packs

    async def async_install(self) -> frozenset[str]:
        """Write the packs, reload the frontend and report themes it did not load.

        Returns:
            The theme names that are shipped but not loaded by the frontend.
        """
        packs = await self.async_load()
        await self._run_blocking(self._store.install, packs)
        await self._frontend.async_reload_themes()
        missing = frozenset(self.theme_names) - self._frontend.loaded_theme_names()
        if missing:
            _LOGGER.warning("%d shipped themes are not loaded by the frontend", len(missing))
        return missing

    def is_server_theme(self, theme: str) -> bool:
        """Return whether a theme is already the server default for light and dark mode."""
        return self._frontend.is_server_theme(theme)

    async def async_select(self, theme: str, *, keep_user_themes: bool = False) -> None:
        """Make a theme the server default and, unless kept, the theme every user sees.

        A theme chosen in a user profile outranks the server default, so selecting a theme
        here also sets the same theme in every profile, as if each user had picked it there.

        Args:
            theme: ``default`` or the name of a shipped theme.
            keep_user_themes: Leave the themes users chose in their profiles untouched.

        Raises:
            ThemeSelectionError: The theme is not shipped by this integration.
            ThemeActivationError: The theme is shipped but the frontend has not loaded it,
                or the profile choices could not be reset.
        """
        if theme not in self.choices:
            raise ThemeSelectionError("theme is not provided by this integration")
        if theme != THEME_DEFAULT and theme not in self._frontend.loaded_theme_names():
            raise ThemeActivationError("theme is not loaded by the frontend")
        # Profiles first: a failed sync leaves the server default unchanged, so a retry repeats the sync.
        if not keep_user_themes and (changed := await self._frontend.async_sync_user_themes(theme)):
            _LOGGER.info("Set the profile theme of %d users to the selected theme", changed)
        await self._frontend.async_select_theme(theme)

    async def async_enable_iframe_theming(self) -> None:
        """Have the frontend theme same-origin iframes such as add-on panels."""
        await self._frontend.async_register_iframe_bridge()

    def disable_iframe_theming(self) -> None:
        """Stop the frontend loading the iframe bridge on its next page load."""
        self._frontend.unregister_iframe_bridge()

    async def async_uninstall(self) -> None:
        """Delete the written files and reload the frontend, also when a file could not be deleted."""
        try:
            await self._run_blocking(self._store.remove_all)
        finally:
            await self._frontend.async_reload_themes()
