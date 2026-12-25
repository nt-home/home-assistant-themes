"""Diagnostics for the theme integration (no identifying data)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import ThemesConfigEntry
from .const import CONF_SECURITY_LABELS

TO_REDACT = {"title", "unique_id", "entry_id", CONF_SECURITY_LABELS}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ThemesConfigEntry) -> dict[str, Any]:
    """Return redacted diagnostics.

    Args:
        hass: The Home Assistant instance.
        entry: The config entry.

    Returns:
        The entry data with identifiers removed, plus pack and theme counts (none while the entry is not loaded).
    """
    manager = getattr(entry, "runtime_data", None)
    packs = manager.packs if manager is not None else ()
    return {
        "entry": async_redact_data(entry.as_dict(), TO_REDACT),
        "packs": [{"pack_id": pack.pack_id, "themes": len(pack.theme_names)} for pack in packs],
    }
