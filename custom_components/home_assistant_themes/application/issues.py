"""Repairs issue helpers (no secrets in placeholders)."""

from __future__ import annotations

from collections.abc import Iterable

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from ..const import DOMAIN, ISSUE_DASHBOARDS_NOT_SHOWN, ISSUE_THEMES_NOT_LOADED, THEMES_DIR_NAME
from ..domain.models import Dashboard

__all__ = ["async_update_not_loaded_issue", "async_update_not_shown_issue"]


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


def async_update_not_shown_issue(hass: HomeAssistant, dashboards: Iterable[Dashboard]) -> None:
    """Raise or clear the issue telling the user that enabled dashboards have no free address.

    Args:
        hass: The Home Assistant instance.
        dashboards: The enabled dashboards that could not be shown.
    """
    titles = ", ".join(dashboard.title for dashboard in dashboards)
    if not titles:
        ir.async_delete_issue(hass, DOMAIN, ISSUE_DASHBOARDS_NOT_SHOWN)
        return
    ir.async_create_issue(
        hass,
        DOMAIN,
        ISSUE_DASHBOARDS_NOT_SHOWN,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ISSUE_DASHBOARDS_NOT_SHOWN,
        translation_placeholders={"dashboards": titles},
    )
