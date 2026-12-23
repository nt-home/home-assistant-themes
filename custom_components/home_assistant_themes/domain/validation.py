"""Allow-list validation of theme documents (TH-001..TH-020, SEC-009, PF-001, PF-009).

Every function is pure and raises :class:`ThemeValidationError` on the first broken rule.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from typing import Any, Final

from .errors import ThemeValidationError
from .limits import (
    MAX_FILE_BYTES,
    MAX_INLINE_IMAGE_BYTES,
    MAX_PACK_ID_LENGTH,
    MAX_THEME_BYTES,
    MAX_THEME_NAME_LENGTH,
)

__all__ = ["validate_pack_id", "validate_theme_name", "validate_themes"]

MODES_KEY: Final = "modes"
LIGHT: Final = "light"
DARK: Final = "dark"
APP_THEME_COLOR: Final = "app-theme-color"
PRIMARY_PREFIX: Final = "ha-color-primary-"
PRIMARY_STEPS: Final = frozenset(
    f"{PRIMARY_PREFIX}{step}" for step in ("05", "10", "20", "30", "40", "50", "60", "70", "80", "90", "95")
)

_PACK_ID = re.compile(r"[a-z][a-z0-9_]*")
_KEY = re.compile(r"[a-z0-9][a-z0-9_-]*")
_FORBIDDEN_FRAGMENTS: Final = (
    "@import",
    "/*",
    "expression(",
    "javascript:",
    ";",
    "{",
    "}",
    "\n",
    "\r",
    "\x0c",
    "\\",
    "<",
    ">",
)
_REMOTE_FRAGMENTS: Final = (
    "//",
    "http:",
    "https:",
    "image-set(",
    "image(",
    "src(",
    "cross-fade(",
    "element(",
    "paint(",
)
_RESERVED_NAMES: Final = frozenset({"default", "none"})
_MODE_KEYS: Final = frozenset({LIGHT, DARK})
# Possessive quantifiers keep a long run of spaces from backtracking.
_URL = re.compile(r"url\(\s*+(['\"]?)([^'\")]*+)\1\s*+\)", re.IGNORECASE)
_SVG_DATA = re.compile(r"data:image/svg\+xml,[A-Za-z0-9%._~!*()/:@,+=?&$-]+")
_CHIP = re.compile(r"md-[a-z0-9-]*-chip-[a-z0-9-]*")
_NO_EFFECT_PREFIXES: Final = (
    "mdc-typography-",
    "switch-checked-",
    "switch-unchecked-",
    "mdc-list-",
    "mdc-drawer-width",
    "mdc-top-app-bar-width",
    "ha-color-shadow-light",
    "ha-color-shadow-dark",
)
_MAX_STATE_SEGMENTS: Final = 3


def validate_pack_id(pack_id: str) -> None:
    """Check that a pack id is a safe file stem.

    Args:
        pack_id: Candidate file stem.

    Raises:
        ThemeValidationError: The id is empty, too long or not lowercase snake case.
    """
    if len(pack_id) > MAX_PACK_ID_LENGTH or not _PACK_ID.fullmatch(pack_id):
        raise ThemeValidationError("TH-019", "pack", "pack id must be lowercase snake case, 32 characters at most")


def validate_theme_name(name: str) -> None:
    """Check a theme name (TH-019).

    Args:
        name: Candidate theme name.

    Raises:
        ThemeValidationError: The name is empty, too long, padded with spaces, reserved or not printable ASCII.
    """
    if not name or len(name) > MAX_THEME_NAME_LENGTH or not name.isascii() or not name.isprintable():
        raise ThemeValidationError("TH-019", "theme", "name must be printable ASCII, 1 to 32 characters")
    if name != name.strip() or name.lower() in _RESERVED_NAMES:
        raise ThemeValidationError("TH-019", "theme", "name must not be padded with spaces or be default or none")


def validate_themes(themes: object, raw_size: int) -> tuple[str, ...]:
    """Validate a whole parsed theme file and return the theme names in file order.

    Args:
        themes: The parsed YAML document.
        raw_size: Size of the file in bytes.

    Returns:
        The theme names defined by the file.

    Raises:
        ThemeValidationError: A rule is broken.
    """
    if raw_size > MAX_FILE_BYTES:
        raise ThemeValidationError("PF-001", "file", "theme file exceeds 256 KiB")
    if not isinstance(themes, Mapping) or not themes:
        raise ThemeValidationError("TH-001", "file", "file must map theme names to variable maps")
    for name, theme in themes.items():
        if not isinstance(name, str):
            raise ThemeValidationError("TH-019", "theme", "theme name must be a string")
        validate_theme_name(name)
        _validate_theme(name, theme)
    return tuple(themes)


def _validate_theme(name: str, theme: object) -> None:
    """Validate one theme definition."""
    if not isinstance(theme, Mapping):
        raise ThemeValidationError("TH-001", name, "theme must be a map of variables")
    modes = theme.get(MODES_KEY)
    if (
        not isinstance(modes, Mapping)
        or not isinstance(modes.get(LIGHT), Mapping)
        or not isinstance(modes.get(DARK), Mapping)
        or not set(modes) <= _MODE_KEYS
    ):
        raise ThemeValidationError("TH-004", name, "theme must define modes.light and modes.dark and nothing else")
    base = {key: value for key, value in theme.items() if key != MODES_KEY}
    light: Mapping[str, Any] = modes[LIGHT]
    dark: Mapping[str, Any] = modes[DARK]
    for scope in (base, light, dark):
        _validate_variables(name, scope)
    if len(json.dumps(theme, ensure_ascii=False).encode()) > MAX_THEME_BYTES:
        raise ThemeValidationError("PF-001", name, "theme exceeds 64 KiB")
    missing = sorted(set(light) - set(dark))
    if missing:
        raise ThemeValidationError(
            "TH-006", f"{name} {missing[0]}", "dark mode must define every key that light mode defines"
        )
    for mode in (light, dark):
        if APP_THEME_COLOR not in mode and APP_THEME_COLOR not in base:
            raise ThemeValidationError("TH-012", name, "set app-theme-color in each mode")
    _validate_primary_scale(name, base, light, dark)


def _validate_variables(theme_name: str, variables: Mapping[str, Any]) -> None:
    """Validate the keys and values of one variable map."""
    for key, value in variables.items():
        where = f"{theme_name} {key}"
        if not isinstance(key, str) or not _KEY.fullmatch(key):
            raise ThemeValidationError("TH-002", where, "key must be lowercase kebab-case without the -- prefix")
        if not isinstance(value, str):
            raise ThemeValidationError("TH-003", where, "value must be a string, quote hex colours")
        _validate_name_effect(where, key)
        _validate_state_key(where, key)
        _validate_value(where, value)


def _validate_name_effect(where: str, key: str) -> None:
    """Reject variables Home Assistant lists as having no effect (TH-010)."""
    if key.startswith(_NO_EFFECT_PREFIXES) or _CHIP.fullmatch(key):
        raise ThemeValidationError("TH-010", where, "variable has no effect in Home Assistant")


def _validate_state_key(where: str, key: str) -> None:
    """Allow only the documented state colour lookup patterns (TH-011)."""
    if not (key.startswith("state-") and key.endswith("-color")):
        return
    segments = key.removeprefix("state-").removesuffix("-color").split("-")
    if not 1 <= len(segments) <= _MAX_STATE_SEGMENTS or "" in segments:
        raise ThemeValidationError("TH-011", where, "use a documented state colour lookup pattern")


def _validate_value(where: str, value: str) -> None:
    """Reject remote, executable or structure-breaking values (SEC-009)."""
    try:
        value.encode()
    except UnicodeEncodeError as err:
        raise ThemeValidationError("TH-003", where, "value must be valid Unicode text") from err
    lowered = value.lower()
    for fragment in _FORBIDDEN_FRAGMENTS:
        if fragment in lowered:
            raise ThemeValidationError("SEC-009", where, "value contains a forbidden fragment")
    matches = list(_URL.finditer(value))
    if lowered.count("url(") != len(matches):
        raise ThemeValidationError("PF-009", where, "malformed url()")
    for match in matches:
        target = match.group(2)
        if len(target.encode()) > MAX_INLINE_IMAGE_BYTES or not _SVG_DATA.fullmatch(target):
            raise ThemeValidationError(
                "PF-009", where, "only percent-encoded data:image/svg+xml of 16 KiB at most is allowed in url()"
            )
    outside_urls = _URL.sub("", lowered)
    for fragment in _REMOTE_FRAGMENTS:
        if fragment in outside_urls:
            raise ThemeValidationError("SEC-009", where, "value contains a forbidden fragment")


def _validate_primary_scale(
    name: str, base: Mapping[str, Any], light: Mapping[str, Any], dark: Mapping[str, Any]
) -> None:
    """Require no primary scale or the complete one (TH-007)."""
    for scope in (base, light, dark):
        present = {key for key in scope if key.startswith(PRIMARY_PREFIX)}
        if present and present != PRIMARY_STEPS:
            raise ThemeValidationError("TH-007", name, "define the complete ha-color-primary scale 05 to 95 or none")
