"""Diagnostics must not expose identifiers or secrets (SR-007, SR-024)."""

from __future__ import annotations

import json

from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from custom_components.home_assistant_themes.const import CONF_SECURITY_DASHBOARD, CONF_SECURITY_LABELS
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


async def test_diagnostics_redacts_the_chosen_labels(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    """A label is named by the user and can describe the home."""
    options = {**entry.options, CONF_SECURITY_DASHBOARD: True, CONF_SECURITY_LABELS: ["annas_bedroom"]}
    hass.config_entries.async_update_entry(entry, options=options)
    assert await setup_entry(hass, entry)
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["entry"]["options"][CONF_SECURITY_DASHBOARD] is True
    assert "annas_bedroom" not in json.dumps(result)


async def test_diagnostics_work_for_an_entry_that_is_not_loaded(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["packs"] == []
    assert entry.entry_id not in json.dumps(result)
