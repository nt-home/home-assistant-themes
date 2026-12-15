"""Config, reconfigure and options flow tests."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.home_assistant_themes.const import CONF_THEME, DOMAIN
from custom_components.home_assistant_themes.domain.errors import ThemeValidationError

from .conftest import FakeFrontend, setup_entry

LIQUID = "NTHome Liquid Glass"
LIST_PACKS = "custom_components.home_assistant_themes.infrastructure.catalog.PackagedThemeCatalog.list_packs"


async def test_user_flow_creates_the_entry(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_THEME: LIQUID})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {CONF_THEME: LIQUID}
    await hass.async_block_till_done()
    assert frontend.set_theme_calls[-1] == {"name": LIQUID, "name_dark": "none"}


async def test_user_flow_aborts_when_a_packaged_theme_is_invalid(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    with patch(LIST_PACKS, side_effect=ThemeValidationError("TH-001", "x", "bad")):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "invalid_theme_pack"


async def test_second_instance_is_refused(hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_reconfigure_changes_the_theme(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    result = await entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_THEME: LIQUID})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.options[CONF_THEME] == LIQUID
    assert frontend.set_theme_calls[-1] == {"name": LIQUID, "name_dark": "none"}


async def test_reconfigure_aborts_when_a_packaged_theme_is_invalid(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    with patch(LIST_PACKS, side_effect=ThemeValidationError("TH-001", "x", "bad")):
        result = await entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "invalid_theme_pack"
    assert SOURCE_RECONFIGURE


async def test_options_flow_changes_the_theme_and_reloads(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_THEME: f"{LIQUID} Contrast"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options[CONF_THEME] == f"{LIQUID} Contrast"
    assert frontend.set_theme_calls[-1] == {"name": f"{LIQUID} Contrast", "name_dark": "none"}


async def test_options_flow_aborts_when_a_packaged_theme_is_invalid(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    with patch(LIST_PACKS, side_effect=ThemeValidationError("TH-001", "x", "bad")):
        result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "invalid_theme_pack"
