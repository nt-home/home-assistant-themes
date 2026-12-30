"""Hardened reader for the YAML files packaged inside the integration."""

from __future__ import annotations

from pathlib import Path

import yaml

from ..const import PACK_SUFFIX
from ..domain.errors import ThemeValidationError
from ..domain.limits import MAX_FILE_BYTES

__all__ = ["definition_files", "read_definition"]


def definition_files(directory: Path) -> list[Path]:
    """Return the YAML files of a folder in name order, ignoring hidden files.

    Args:
        directory: Folder holding packaged files; a missing folder has no files.

    Returns:
        The files.
    """
    return sorted(path for path in directory.glob(f"*{PACK_SUFFIX}") if not path.name.startswith("."))


def read_definition(path: Path) -> tuple[str, object]:
    """Read one packaged file and parse it safely.

    Args:
        path: The file to read.

    Returns:
        The text of the file and the parsed document.

    Raises:
        ThemeValidationError: The file is too large, unreadable, or uses an alias or a duplicate key.
    """
    name = path.stem
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            raise ThemeValidationError("PF-001", name, "file exceeds 256 KiB")
        text = path.read_text(encoding="utf-8")
        return text, _parse_safely(text, name)
    except (
        OSError,
        ValueError,
        RecursionError,
        yaml.YAMLError,
        # PyYAML lets these escape for a value that does not fit its explicit tag, such as ``!!int ""``.
        LookupError,
        AttributeError,
        OverflowError,
    ) as err:
        raise ThemeValidationError("TH-001", name, "file is not readable UTF-8 YAML") from err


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
