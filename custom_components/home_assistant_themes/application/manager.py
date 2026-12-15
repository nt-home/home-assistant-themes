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

    async def async_select(self, theme: str) -> None:
        """Make a theme the server default.

        Args:
            theme: ``default`` or the name of a shipped theme.

        Raises:
            ThemeSelectionError: The theme is not shipped by this integration.
            ThemeActivationError: The theme is shipped but the frontend has not loaded it.
        """
        if theme not in self.choices:
            raise ThemeSelectionError("theme is not provided by this integration")
        if theme != THEME_DEFAULT and theme not in self._frontend.loaded_theme_names():
            raise ThemeActivationError("theme is not loaded by the frontend")
        await self._frontend.async_select_theme(theme)

    async def async_uninstall(self) -> None:
        """Delete the written files and reload the frontend."""
        await self._run_blocking(self._store.remove_all)
        await self._frontend.async_reload_themes()
