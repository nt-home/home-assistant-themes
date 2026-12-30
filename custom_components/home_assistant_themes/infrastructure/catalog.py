"""Catalog of the theme packs packaged inside the integration."""

from __future__ import annotations

from pathlib import Path

from ..domain.errors import ThemeValidationError
from ..domain.models import ThemePack
from ..domain.validation import validate_pack_id, validate_themes
from .yaml_reader import definition_files, read_definition

__all__ = ["PackagedThemeCatalog"]


class PackagedThemeCatalog:
    """Read and validate every ``*.yaml`` pack in one folder."""

    def __init__(self, directory: Path) -> None:
        """Create the catalog.

        Args:
            directory: Folder holding the packaged theme files.
        """
        self._directory = directory

    def list_packs(self) -> tuple[ThemePack, ...]:
        """Return every pack, validated and ordered by pack id.

        Returns:
            The validated packs.

        Raises:
            ThemeValidationError: A pack is unreadable or breaks a rule.
        """
        packs = tuple(self._load(path) for path in definition_files(self._directory))
        seen: set[str] = set()
        for pack in packs:
            for name in pack.theme_names:
                if name in seen:
                    raise ThemeValidationError("TH-019", pack.pack_id, "theme name is already used by another pack")
                seen.add(name)
        return packs

    @staticmethod
    def _load(path: Path) -> ThemePack:
        """Load and validate one pack file."""
        pack_id = path.stem
        validate_pack_id(pack_id)
        text, document = read_definition(path)
        names = validate_themes(document, len(text.encode("utf-8")))
        return ThemePack(pack_id=pack_id, theme_names=names, text=text)
