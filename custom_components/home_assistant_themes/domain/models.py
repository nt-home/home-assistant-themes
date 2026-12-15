"""Immutable domain models."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThemePack:
    """One validated theme file shipped with the integration.

    Attributes:
        pack_id: File stem of the pack, lowercase snake case.
        theme_names: Names of the themes the file defines, in file order.
        text: Validated UTF-8 text of the file, copied unchanged to the themes folder.
    """

    pack_id: str
    theme_names: tuple[str, ...]
    text: str

    @property
    def title(self) -> str:
        """Return a human readable title derived from the pack id."""
        return self.pack_id.replace("_", " ").title()
