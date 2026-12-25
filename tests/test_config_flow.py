"""Config, reconfigure and options flow tests."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.home_assistant_themes.const import (
    CONF_SECURITY_DASHBOARD,
    CONF_SECURITY_LABELS,
    CONF_THEME,
    DOMAIN,
    SECTION_DASHBOARDS,
)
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
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_THEME: f"{LIQUID} Contrast", SECTION_DASHBOARDS: {}}
    )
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


@pytest.mark.parametrize("flow", ["options", "reconfigure"])
async def test_form_preselects_a_valid_choice_when_the_stored_theme_vanished(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry, flow: str
) -> None:
    """Regression: the form offered the vanished theme as default and then refused it on submit."""
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: "Removed Theme"})
    assert await setup_entry(hass, entry)
    if flow == "options":
        result = await hass.config_entries.options.async_init(entry.entry_id)
    else:
        result = await entry.start_reconfigure_flow(hass)
    submitted = {SECTION_DASHBOARDS: {}} if flow == "options" else {}
    assert result["data_schema"](submitted)[CONF_THEME] == "default"


async def test_security_dashboard_is_off_until_it_is_switched_on(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_THEME: LIQUID, SECTION_DASHBOARDS: {}}
    )
    assert result["data"] == {CONF_THEME: LIQUID, CONF_SECURITY_DASHBOARD: False, CONF_SECURITY_LABELS: []}


async def test_options_flow_stores_the_dashboard_choice_and_offers_it_again(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    chosen = {CONF_SECURITY_DASHBOARD: True, CONF_SECURITY_LABELS: ["cctv"]}
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_THEME: "default", SECTION_DASHBOARDS: chosen}
    )
    assert result["data"] == {CONF_THEME: "default", **chosen}
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    form = result["data_schema"].schema[SECTION_DASHBOARDS].schema.schema
    label_field = next(key for key in form if key == CONF_SECURITY_LABELS)
    assert label_field.description == {"suggested_value": ["cctv"]}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_THEME: "default", SECTION_DASHBOARDS: {}}
    )
    assert result["data"] == {CONF_THEME: "default", CONF_SECURITY_DASHBOARD: True, CONF_SECURITY_LABELS: []}


async def test_reconfigure_keeps_the_dashboard_choice(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    chosen = {CONF_SECURITY_DASHBOARD: True, CONF_SECURITY_LABELS: ["cctv"]}
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: "default", **chosen})
    assert await setup_entry(hass, entry)
    result = await entry.start_reconfigure_flow(hass)
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_THEME: LIQUID})
    await hass.async_block_till_done()
    assert entry.options == {CONF_THEME: LIQUID, **chosen}
