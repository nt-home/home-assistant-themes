"""Diagnostics must not expose identifiers or secrets (SR-007, SR-024)."""

from __future__ import annotations

import json
from pathlib import Path

from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from custom_components.home_assistant_themes.diagnostics import async_get_config_entry_diagnostics

from .conftest import FakeFrontend, setup_entry


async def test_diagnostics_redacts_identifiers(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["packs"] == [{"pack_id": "liquid_glass", "themes": 2}]
    dumped = json.dumps(result)
    assert entry.entry_id not in dumped
    assert "Home Assistant Themes" not in result["entry"]["title"]
    assert result["entry"]["data"] == {}


async def test_diagnostics_list_the_dashboards(
    hass: HomeAssistant, frontend: FakeFrontend, dashboard_dir: Path, entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(entry, options={"dashboards": ["rooms"]})
    assert await setup_entry(hass, entry)
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["dashboards"] == [
        {"dashboard_id": "energy_overview", "published": False},
        {"dashboard_id": "rooms", "published": True},
    ]


async def test_diagnostics_work_for_an_entry_that_is_not_loaded(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["packs"] == []
    assert entry.entry_id not in json.dumps(result)
