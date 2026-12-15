"""Ports implemented by the infrastructure layer."""

from __future__ import annotations

from typing import Protocol

from .models import ThemePack


class ThemeCatalog(Protocol):
    """Source of the validated theme packs shipped with the integration."""

    def list_packs(self) -> tuple[ThemePack, ...]:
        """Return every shipped pack, validated, ordered by pack id."""
        ...


class ThemeStore(Protocol):
    """Destination folder owned by the integration inside the themes directory."""

    def install(self, packs: tuple[ThemePack, ...]) -> None:
        """Write the packs and delete managed files that are no longer shipped."""
        ...

    def remove_all(self) -> None:
        """Delete every file the integration wrote."""
        ...


class FrontendPort(Protocol):
    """Home Assistant frontend operations used to publish themes."""

    async def async_reload_themes(self) -> None:
        """Make the frontend re-read the theme files."""
        ...

    async def async_select_theme(self, name: str) -> None:
        """Set the server default theme, ``default`` selecting the standard theme."""
        ...

    def loaded_theme_names(self) -> frozenset[str]:
        """Return the names of the themes the frontend currently knows."""
        ...

    def is_server_theme(self, name: str) -> bool:
        """Return whether ``name`` is already the server default for light and dark mode."""
        ...

    async def async_sync_user_themes(self, name: str) -> int:
        """Show ``name`` as the profile theme of every user and return how many users changed."""
        ...

    async def async_register_iframe_bridge(self) -> None:
        """Serve the iframe theme bridge and have the frontend load it."""
        ...

    def unregister_iframe_bridge(self) -> None:
        """Stop the frontend loading the iframe theme bridge."""
        ...
