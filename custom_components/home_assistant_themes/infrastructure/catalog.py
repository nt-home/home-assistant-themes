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
        packs = tuple(self._load(path) for path in files)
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
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                raise ThemeValidationError("PF-001", pack_id, "theme file exceeds 256 KiB")
            text = path.read_text(encoding="utf-8")
            document = _parse_safely(text, pack_id)
        except (OSError, UnicodeDecodeError, ValueError, RecursionError, yaml.YAMLError) as err:
            raise ThemeValidationError("TH-001", pack_id, "file is not readable UTF-8 YAML") from err
        names = validate_themes(document, len(text.encode("utf-8")))
        return ThemePack(pack_id=pack_id, theme_names=names, text=text)


def _parse_safely(text: str, pack_id: str) -> object:
    """Parse one YAML document with the safe loader, refusing aliases and duplicate keys (TR-VAL-03).

    The node graph is checked before any value is built, so an alias bomb is never expanded.

    Raises:
        ThemeValidationError: The document uses an alias or repeats a mapping key.
    """
    loader = yaml.SafeLoader(text)
    try:
        node = loader.get_single_node()
        if node is None:
            return None
        _reject_aliases_and_duplicates(node, pack_id)
        return loader.construct_document(node)
    finally:
        loader.dispose()


def _reject_aliases_and_duplicates(root: yaml.Node, pack_id: str) -> None:
    """Walk the node graph once and reject a node reached twice or a repeated key."""
    seen: set[int] = set()
    pending = [root]
    while pending:
        node = pending.pop()
        if id(node) in seen:
            raise ThemeValidationError("TR-VAL-03", pack_id, "aliases are not allowed")
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            keys = [key.value for key, _ in node.value if isinstance(key, yaml.ScalarNode)]
            if len(keys) != len(set(keys)):
                raise ThemeValidationError("TR-VAL-03", pack_id, "duplicate keys are not allowed")
            pending.extend(child for pair in node.value for child in pair)
        elif isinstance(node, yaml.SequenceNode):
            pending.extend(node.value)
