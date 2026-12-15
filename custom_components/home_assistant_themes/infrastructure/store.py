"""Folder owned by the integration inside the Home Assistant themes directory."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.util.file import WriteError, write_utf8_file_atomic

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
            root = self._confined_root()
            targets = {pack.pack_id: self._target(root, pack.pack_id) for pack in packs}
            for pack in packs:
                write_utf8_file_atomic(str(targets[pack.pack_id]), pack.text)
            for stale in self._managed_files(root) - set(targets.values()):
                stale.unlink(missing_ok=True)
        except (OSError, WriteError) as err:
            _LOGGER.error("Could not write theme files: %s", type(err).__name__)
            raise ThemeStorageError("theme folder is not writable") from err

    def remove_all(self) -> None:
        """Delete every managed file, then the folder if nothing else is in it.

        Raises:
            ThemeStorageError: A file cannot be deleted.
        """
        try:
            if not self._root.is_dir() and not self._root.is_symlink():
                return
            root = self._confined_root()
            for managed in self._managed_files(root):
                managed.unlink(missing_ok=True)
            if not any(root.iterdir()):
                root.rmdir()
        except OSError as err:
            _LOGGER.error("Could not remove theme files: %s", type(err).__name__)
            raise ThemeStorageError("theme files cannot be removed") from err

    def _confined_root(self) -> Path:
        """Return the folder with every parent link resolved, refusing a root that is itself a link (SEC-006).

        Raises:
            ThemeStorageError: The folder is a symbolic link.
        """
        if self._root.is_symlink():
            raise ThemeStorageError("theme folder must not be a symbolic link")
        return self._root.resolve()

    @staticmethod
    def _managed_files(root: Path) -> set[Path]:
        """Return the pack files currently in the folder."""
        return {path for path in root.glob(f"*{PACK_SUFFIX}") if path.is_file() and not path.name.startswith(".")}

    @staticmethod
    def _target(root: Path, pack_id: str) -> Path:
        """Return the file for a pack id, confined to the folder (SEC-006).

        Raises:
            ThemeStorageError: The file is a symbolic link, which could lead out of the folder.
        """
        validate_pack_id(pack_id)
        target = root / f"{pack_id}{PACK_SUFFIX}"
        if target.is_symlink():
            raise ThemeStorageError("pack path is a symbolic link")
        return target
