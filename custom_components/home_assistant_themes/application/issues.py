"""Repairs issue helpers (no secrets in placeholders)."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from ..const import DOMAIN, ISSUE_THEMES_NOT_LOADED, THEMES_DIR_NAME

__all__ = ["async_update_not_loaded_issue"]


def async_update_not_loaded_issue(hass: HomeAssistant, missing_count: int) -> None:
    """Raise or clear the issue telling the user the themes folder is not included.

    Args:
        hass: The Home Assistant instance.
        missing_count: Number of shipped themes the frontend did not load.
    """
    if not missing_count:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_THEMES_NOT_LOADED)
        return
    ir.async_create_issue(
        hass,
        DOMAIN,
        ISSUE_THEMES_NOT_LOADED,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_THEMES_NOT_LOADED,
        translation_placeholders={"folder": THEMES_DIR_NAME},
    )
