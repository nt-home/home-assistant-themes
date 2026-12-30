"""Allow-list validation of dashboard definitions (DSH-R02 to DSH-R07).

Every function is pure and raises :class:`ThemeValidationError` on the first broken rule.
"""

from __future__ import annotations

import html
import math
import re
from collections.abc import Mapping
from typing import Any, Final

from .errors import ThemeValidationError
from .limits import MAX_DASHBOARD_DEPTH, MAX_DASHBOARD_TITLE_LENGTH
from .models import Dashboard
from .validation import validate_pack_id

__all__ = ["build_dashboard"]

KEY_TITLE: Final = "title"
KEY_ICON: Final = "icon"
KEY_REQUIRE_ADMIN: Final = "require_admin"
KEY_SHOW_IN_SIDEBAR: Final = "show_in_sidebar"
KEY_CONFIG: Final = "config"
KEY_VIEWS: Final = "views"
KEY_STRATEGY: Final = "strategy"
KEY_RESOURCES: Final = "resources"
KEY_TYPE: Final = "type"

_REQUIRED_KEYS: Final = frozenset({KEY_TITLE, KEY_ICON, KEY_CONFIG})
_ALLOWED_KEYS: Final = _REQUIRED_KEYS | {KEY_REQUIRE_ADMIN, KEY_SHOW_IN_SIDEBAR}
_ICON = re.compile(r"mdi:[a-z0-9]+(?:-[a-z0-9]+)*")
# Everything that is not part of Home Assistant carries the prefix ``custom:``, so a colon is never native.
_NATIVE_TYPE = re.compile(r"[a-z][a-z0-9_-]*")
# Browsers drop these characters inside an address, so they are dropped before the check.
_IGNORED_IN_ADDRESS = re.compile(r"[\x00-\x1f\x7f]")
_REMOTE_ADDRESS = re.compile(
    r"(?<![a-z])(?:https?:|wss?:|ftps?:|file:/|blob:|javascript:|vbscript:)"
    r"|(?<![a-z])data: *(?:[;,]|(?:application|audio|font|image|message|model|multipart|text|video)/)"
    r"|(?:^|[\"'(=<]|\]:) *[/\\]{2}",
    re.IGNORECASE,
)
# Largest whole number that JavaScript represents exactly.
_MAX_INTEGER: Final = 2**53 - 1


def build_dashboard(dashboard_id: str, document: object) -> Dashboard:
    """Validate a parsed definition file and return the dashboard.

    Args:
        dashboard_id: File stem of the definition.
        document: The parsed YAML document.

    Returns:
        The dashboard.

    Raises:
        ThemeValidationError: A rule is broken.
    """
    validate_pack_id(dashboard_id)
    if not isinstance(document, Mapping):
        raise ThemeValidationError("DSH-R03", dashboard_id, "file must be a map of dashboard settings")
    keys = set(document)
    if not keys <= _ALLOWED_KEYS or not keys >= _REQUIRED_KEYS:
        raise ThemeValidationError(
            "DSH-R03", dashboard_id, "set title, icon and config, and only require_admin and show_in_sidebar besides"
        )
    _validate_title(dashboard_id, document[KEY_TITLE])
    icon = document[KEY_ICON]
    if not isinstance(icon, str) or not _ICON.fullmatch(icon):
        raise ThemeValidationError("DSH-R03", dashboard_id, "icon must be a Material Design icon such as mdi:sofa")
    require_admin = document.get(KEY_REQUIRE_ADMIN, False)
    show_in_sidebar = document.get(KEY_SHOW_IN_SIDEBAR, True)
    if not isinstance(require_admin, bool) or not isinstance(show_in_sidebar, bool):
        raise ThemeValidationError("DSH-R03", dashboard_id, "require_admin and show_in_sidebar must be true or false")
    config = document[KEY_CONFIG]
    _validate_config(dashboard_id, config)
    return Dashboard(
        dashboard_id=dashboard_id,
        title=document[KEY_TITLE],
        icon=icon,
        config=config,
        require_admin=require_admin,
        show_in_sidebar=show_in_sidebar,
    )


def _validate_title(dashboard_id: str, title: object) -> None:
    """Require a short printable title without padding (DSH-R03)."""
    if (
        not isinstance(title, str)
        or not title.isprintable()
        or title != title.strip()
        or not 1 <= len(title) <= MAX_DASHBOARD_TITLE_LENGTH
    ):
        raise ThemeValidationError("DSH-R03", dashboard_id, "title must be 1 to 64 printable characters, not padded")
    _validate_text(dashboard_id, title)


def _validate_config(dashboard_id: str, config: object) -> None:
    """Require one source of views and check every nested value (DSH-R04 to DSH-R07)."""
    if not isinstance(config, Mapping) or KEY_RESOURCES in config or (KEY_VIEWS in config) == (KEY_STRATEGY in config):
        raise ThemeValidationError("DSH-R04", dashboard_id, "config needs either views or strategy, and no resources")
    content = config.get(KEY_VIEWS, config.get(KEY_STRATEGY))
    if not content or not isinstance(content, list if KEY_VIEWS in config else Mapping):
        raise ThemeValidationError("DSH-R04", dashboard_id, "views must be a filled list, strategy a filled map")
    pending: list[tuple[object, int]] = [(config, 1)]
    while pending:
        value, depth = pending.pop()
        if depth > MAX_DASHBOARD_DEPTH:
            raise ThemeValidationError("DSH-R07", dashboard_id, "config is nested too deeply")
        if isinstance(value, Mapping):
            _validate_keys(dashboard_id, value)
            pending.extend((child, depth + 1) for child in value.values())
        elif isinstance(value, list):
            pending.extend((child, depth + 1) for child in value)
        else:
            _validate_scalar(dashboard_id, value)


def _validate_keys(dashboard_id: str, value: Mapping[Any, Any]) -> None:
    """Require text keys and native types only (DSH-R05, DSH-R07)."""
    for key in value:
        if not isinstance(key, str):
            raise ThemeValidationError("DSH-R07", dashboard_id, "keys must be text, quote keys such as on and off")
        _validate_scalar(dashboard_id, key)
    kind = value.get(KEY_TYPE)
    if isinstance(kind, str) and not _NATIVE_TYPE.fullmatch(kind):
        raise ThemeValidationError("DSH-R05", dashboard_id, "only cards and strategies of Home Assistant are allowed")


def _validate_scalar(dashboard_id: str, value: object) -> None:
    """Allow text without remote addresses, exact numbers, booleans and null (DSH-R06, DSH-R07)."""
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, str):
        _validate_text(dashboard_id, value)
    # The size comes first, because a huge integer cannot be converted for the check of finite numbers.
    elif not isinstance(value, int | float) or not abs(value) <= _MAX_INTEGER or not math.isfinite(value):
        raise ThemeValidationError("DSH-R07", dashboard_id, "values must be text, numbers, true, false or null")


def _validate_text(dashboard_id: str, value: str) -> None:
    """Refuse text that is not valid Unicode or holds a remote or script address, also in HTML notation.

    An address that a template builds at run time cannot be found here; the review of a new file covers it.
    """
    try:
        value.encode()
    except UnicodeEncodeError as err:
        raise ThemeValidationError("DSH-R07", dashboard_id, "text must be valid Unicode") from err
    if _REMOTE_ADDRESS.search(_IGNORED_IN_ADDRESS.sub("", html.unescape(value))):
        raise ThemeValidationError("DSH-R06", dashboard_id, "remote, script and data addresses are not allowed")
