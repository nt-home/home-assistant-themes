"""Catalog of the theme packs packaged inside the integration."""

from __future__ import annotations

from pathlib import Path

import yaml

from ..const import PACK_SUFFIX
from ..domain.errors import ThemeValidationError
from ..domain.limits import MAX_FILE_BYTES
from ..domain.models import ThemePack
from ..domain.validation import validate_pack_id, validate_themes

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
        files = sorted(path for path in self._directory.glob(f"*{PACK_SUFFIX}") if not path.name.startswith("."))
        return tuple(self._load(path) for path in files)

    @staticmethod
    def _load(path: Path) -> ThemePack:
        """Load and validate one pack file."""
        pack_id = path.stem
        validate_pack_id(pack_id)
        if path.stat().st_size > MAX_FILE_BYTES:
            raise ThemeValidationError("PF-001", pack_id, "theme file exceeds 256 KiB")
        try:
            text = path.read_text(encoding="utf-8")
            document = yaml.safe_load(text)
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as err:
            raise ThemeValidationError("TH-001", pack_id, "file is not readable UTF-8 YAML") from err
        names = validate_themes(document, len(text.encode("utf-8")))
        return ThemePack(pack_id=pack_id, theme_names=names, text=text)
