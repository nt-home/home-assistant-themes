"""Folder owned by the integration inside the Home Assistant themes directory."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.util.file import write_utf8_file_atomic

from ..const import PACK_SUFFIX
from ..domain.errors import ThemeStorageError
from ..domain.models import ThemePack
from ..domain.validation import validate_pack_id

__all__ = ["DirectoryThemeStore"]

_LOGGER = logging.getLogger(__name__)


class DirectoryThemeStore:
    """Write theme packs into one dedicated folder and nothing outside it."""

    def __init__(self, root: Path) -> None:
        """Create the store.

        Args:
            root: Folder the integration owns, for example ``<config>/themes/home_assistant_themes``.
        """
        self._root = root

    def install(self, packs: tuple[ThemePack, ...]) -> None:
        """Write the packs and delete managed files that are no longer shipped.

        Args:
            packs: Validated packs to write.

        Raises:
            ThemeStorageError: The folder cannot be created or a file cannot be written.
        """
        try:
            self._root.mkdir(parents=True, exist_ok=True)
            keep = {self._target(pack.pack_id) for pack in packs}
            for pack in packs:
                write_utf8_file_atomic(str(self._target(pack.pack_id)), pack.text)
            for stale in self._managed_files() - keep:
                stale.unlink()
        except OSError as err:
            _LOGGER.error("Could not write theme files: %s", type(err).__name__)
            raise ThemeStorageError("theme folder is not writable") from err

    def remove_all(self) -> None:
        """Delete every managed file, then the folder if nothing else is in it.

        Raises:
            ThemeStorageError: A file cannot be deleted.
        """
        if not self._root.is_dir():
            return
        try:
            for managed in self._managed_files():
                managed.unlink()
            if not any(self._root.iterdir()):
                self._root.rmdir()
        except OSError as err:
            _LOGGER.error("Could not remove theme files: %s", type(err).__name__)
            raise ThemeStorageError("theme files cannot be removed") from err

    def _managed_files(self) -> set[Path]:
        """Return the pack files currently in the folder."""
        return {path for path in self._root.glob(f"*{PACK_SUFFIX}") if path.is_file() and not path.name.startswith(".")}

    def _target(self, pack_id: str) -> Path:
        """Return the file for a pack id, confined to the folder (SEC-006).

        Raises:
            ThemeStorageError: The id would leave the folder.
        """
        validate_pack_id(pack_id)
        target = (self._root / f"{pack_id}{PACK_SUFFIX}").resolve()
        if not target.is_relative_to(self._root.resolve()):
            raise ThemeStorageError("pack path escapes the theme folder")
        return target
