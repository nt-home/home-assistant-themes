"""Showing and hiding dashboards through the switch, the options form and the entry lifecycle (DSH-01)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.frontend import DATA_PANELS, async_register_built_in_panel
from homeassistant.components.lovelace import LOVELACE_DATA
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EntityCategory
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry, MockUser

from custom_components.home_assistant_themes.application.factory import create_dashboard_manager
from custom_components.home_assistant_themes.const import (
    CONF_DASHBOARDS,
    CONF_THEME,
    DOMAIN,
    ISSUE_DASHBOARDS_NOT_SHOWN,
)
from custom_components.home_assistant_themes.domain.errors import DashboardPublishError

from .conftest import setup_entry

SWITCH = "switch.home_assistant_themes_rooms_dashboard"
ROOMS = "nthome-rooms"
ENERGY = "nthome-energy-overview"

pytestmark = pytest.mark.usefixtures("frontend", "dashboard_dir")


def _shown(hass: HomeAssistant) -> set[str]:
    panels = {path for path in hass.data.get(DATA_PANELS, {}) if path.startswith("nthome-")}
    assert panels == {path for path in hass.data[LOVELACE_DATA].dashboards if path and path.startswith("nthome-")}
    return panels


async def _switch(hass: HomeAssistant, action: str, context: Context | None = None) -> None:
    await hass.services.async_call("switch", action, {"entity_id": SWITCH}, blocking=True, context=context)


async def _submit_options(hass: HomeAssistant, entry: MockConfigEntry, dashboards: dict[str, Any]) -> None:
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_THEME: "default", CONF_DASHBOARDS: dashboards}
    )
    await hass.async_block_till_done()


async def test_every_dashboard_is_off_by_default(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    assert _shown(hass) == set()
    state = hass.states.get(SWITCH)
    assert state is not None and state.state == "off"
    assert state.attributes["icon"] == "mdi:sofa"
    registered = er.async_get(hass).async_get(SWITCH)
    assert registered is not None and registered.entity_category is EntityCategory.CONFIG


async def test_switch_shows_and_hides_the_dashboard(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    assert _shown(hass) == {ROOMS}
    assert hass.states.get(SWITCH).state == "on"
    assert entry.options == {CONF_THEME: "default", CONF_DASHBOARDS: ["rooms"]}
    panel = hass.data[DATA_PANELS][ROOMS]
    assert (panel.sidebar_title, panel.sidebar_icon, panel.config) == ("Rooms", "mdi:sofa", {"mode": "yaml"})
    await _switch(hass, "turn_off")
    assert _shown(hass) == set()
    assert hass.states.get(SWITCH).state == "off"
    assert entry.options[CONF_DASHBOARDS] == []


async def test_dashboard_is_served_read_only(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    dashboard = hass.data[LOVELACE_DATA].dashboards[ROOMS]
    assert await dashboard.async_get_info() == {"mode": "yaml", "views": 1}
    assert (await dashboard.async_load(False))["views"][0]["title"] == "Rooms"
    assert await dashboard.async_json(False)
    with pytest.raises(HomeAssistantError):
        await dashboard.async_save({})
    with pytest.raises(HomeAssistantError):
        await dashboard.async_delete()


async def test_choice_survives_a_reload_and_leaves_with_the_entry(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert _shown(hass) == {ROOMS}
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert _shown(hass) == set()


async def test_removing_the_integration_removes_its_dashboards(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert _shown(hass) == set()


async def test_options_form_sets_exactly_the_ticked_dashboards(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _submit_options(hass, entry, {"enabled": ["rooms", "energy_overview"]})
    assert _shown(hass) == {ROOMS, ENERGY}
    assert hass.states.get(SWITCH).state == "on"
    await _submit_options(hass, entry, {"enabled": ["energy_overview"]})
    assert _shown(hass) == {ENERGY}
    await _submit_options(hass, entry, {})
    assert _shown(hass) == set()
    assert entry.options == {CONF_THEME: "default", CONF_DASHBOARDS: []}


async def test_options_form_ticks_the_enabled_dashboards_only(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_DASHBOARDS: ["rooms", "vanished"]})
    assert await setup_entry(hass, entry)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    fields = result["data_schema"].schema[CONF_DASHBOARDS].schema.schema
    (field,) = fields
    assert field.description == {"suggested_value": ["rooms"]}
    assert fields[field].config["options"] == [
        {"value": "energy_overview", "label": "Energy"},
        {"value": "rooms", "label": "Rooms"},
    ]


async def test_changing_the_theme_elsewhere_keeps_the_dashboards(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.home_assistant_themes_theme", "option": "NTHome Liquid Glass"},
        blocking=True,
    )
    assert entry.options == {CONF_THEME: "NTHome Liquid Glass", CONF_DASHBOARDS: ["rooms"]}
    result = await entry.start_reconfigure_flow(hass)
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_THEME: "default"})
    await hass.async_block_till_done()
    assert entry.options == {CONF_THEME: "default", CONF_DASHBOARDS: ["rooms"]}
    assert _shown(hass) == {ROOMS}


@pytest.mark.parametrize("action", ["turn_on", "turn_off"])
async def test_non_admin_is_refused_and_audited(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    hass_admin_user: MockUser,
    caplog: pytest.LogCaptureFixture,
    action: str,
) -> None:
    assert await setup_entry(hass, entry)
    plain = await hass.auth.async_create_user("Plain", group_ids=[GROUP_ID_USER])
    before = dict(entry.options)
    with pytest.raises(Unauthorized):
        await _switch(hass, action, Context(user_id=plain.id))
    assert "Audit: dashboard change refused" in caplog.text
    assert plain.id not in caplog.text.split("Audit: dashboard change refused")[1].splitlines()[0]
    assert dict(entry.options) == before and _shown(hass) == set()


async def test_used_address_is_left_alone_and_explained(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    async_register_built_in_panel(hass, "lovelace", frontend_url_path=ROOMS, sidebar_title="Mine")
    with pytest.raises(HomeAssistantError) as err:
        await _switch(hass, "turn_on")
    assert err.value.translation_key == "dashboard_not_shown"
    assert not entry.options.get(CONF_DASHBOARDS)
    await _switch(hass, "turn_off")
    assert hass.data[DATA_PANELS][ROOMS].sidebar_title == "Mine"


async def test_used_address_at_setup_raises_an_issue_that_clears(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_DASHBOARDS: ["rooms", "energy_overview"]})
    async_register_built_in_panel(hass, "lovelace", frontend_url_path=ROOMS, sidebar_title="Mine")
    assert await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(SWITCH).state == "off"
    assert set(hass.data[LOVELACE_DATA].dashboards) == {ENERGY}
    issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_DASHBOARDS_NOT_SHOWN)
    assert issue is not None and issue.translation_placeholders == {"dashboards": "Rooms"}
    await _switch(hass, "turn_off")
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_DASHBOARDS_NOT_SHOWN) is None
    assert hass.data[DATA_PANELS][ROOMS].sidebar_title == "Mine"


async def test_dashboards_need_the_lovelace_integration(hass: HomeAssistant) -> None:
    del hass.data[LOVELACE_DATA]
    manager = create_dashboard_manager(hass)
    await manager.async_load()
    assert manager.published == ()
    with pytest.raises(DashboardPublishError):
        manager.show("rooms")
    with pytest.raises(DashboardPublishError):
        manager.show("unknown")
    manager.hide("unknown")
    assert not manager.is_published("unknown")


async def test_vanished_dashboard_is_ignored_and_its_switch_removed(
    hass: HomeAssistant, entry: MockConfigEntry, dashboard_dir: Path
) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    (dashboard_dir / "rooms.yaml").unlink()
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert await setup_entry(hass, entry)
    assert _shown(hass) == set()
    registry = er.async_get(hass)
    assert registry.async_get(SWITCH) is None
    assert registry.async_get("switch.home_assistant_themes_energy_dashboard") is not None
    assert registry.async_get("select.home_assistant_themes_theme") is not None


async def test_invalid_file_does_not_affect_themes(
    hass: HomeAssistant, entry: MockConfigEntry, dashboard_dir: Path
) -> None:
    (dashboard_dir / "rooms.yaml").write_text("title: [")
    assert await setup_entry(hass, entry)
    assert hass.states.get("select.home_assistant_themes_theme") is not None
    assert hass.states.get("switch.home_assistant_themes_energy_dashboard") is not None
    assert hass.states.get(SWITCH) is None


async def test_failed_platform_setup_leaves_no_dashboard(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_DASHBOARDS: ["rooms"]})
    with patch.object(hass.config_entries, "async_forward_entry_setups", side_effect=RuntimeError("boom")):
        assert not await setup_entry(hass, entry)
    assert _shown(hass) == set()


async def test_entry_of_an_earlier_version_is_migrated_with_dashboards_off(hass: HomeAssistant) -> None:
    """DSH-NF-08."""
    old = MockConfigEntry(domain=DOMAIN, version=1, minor_version=0, options={CONF_THEME: "NTHome Liquid Glass"})
    old.add_to_hass(hass)
    assert await setup_entry(hass, old)
    assert (old.version, old.minor_version) == (1, 1)
    assert old.options == {CONF_THEME: "NTHome Liquid Glass", CONF_DASHBOARDS: []}
    assert _shown(hass) == set()


async def test_entry_of_a_later_minor_version_is_left_as_it_is(hass: HomeAssistant) -> None:
    newer = MockConfigEntry(domain=DOMAIN, version=1, minor_version=2, options={CONF_THEME: "default", "new": 1})
    newer.add_to_hass(hass)
    assert await setup_entry(hass, newer)
    assert newer.minor_version == 2 and newer.options == {CONF_THEME: "default", "new": 1}


async def test_entry_of_a_later_major_version_is_refused(hass: HomeAssistant) -> None:
    new = MockConfigEntry(domain=DOMAIN, version=2, options={})
    new.add_to_hass(hass)
    assert not await setup_entry(hass, new)
    assert new.state is ConfigEntryState.MIGRATION_ERROR


async def test_real_lovelace_lists_and_serves_the_dashboard(
    hass: HomeAssistant, entry: MockConfigEntry, hass_ws_client: Any
) -> None:
    """Drive the genuine ``lovelace`` integration, because the adapter uses its internals (D23)."""
    del hass.data[LOVELACE_DATA]
    hass.config.components.remove("lovelace")
    del hass.http
    assert await async_setup_component(hass, "lovelace", {})
    client = await hass_ws_client(hass)
    with patch(
        "custom_components.home_assistant_themes.infrastructure.frontend.FrontendAdapter.async_register_scripts"
    ):
        assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    await client.send_json_auto_id({"type": "lovelace/dashboards/list"})
    listed = (await client.receive_json())["result"]
    assert [item["title"] for item in listed if item["url_path"] == ROOMS] == ["Rooms"]
    await client.send_json_auto_id({"type": "lovelace/config", "url_path": ROOMS})
    assert (await client.receive_json())["result"]["views"][0]["title"] == "Rooms"
    await client.send_json_auto_id({"type": "lovelace/config/save", "url_path": ROOMS, "config": {}})
    assert not (await client.receive_json())["success"]
    await _switch(hass, "turn_off")
    await client.send_json_auto_id({"type": "lovelace/config", "url_path": ROOMS})
    assert (await client.receive_json())["error"]["code"] == "config_not_found"


async def test_removal_after_a_failed_unload_hides_the_dashboards(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    with patch.object(hass.config_entries, "async_unload_platforms", return_value=False):
        await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert _shown(hass) == set()


async def test_one_hostile_file_does_not_stop_the_setup(
    hass: HomeAssistant, entry: MockConfigEntry, dashboard_dir: Path
) -> None:
    """Regression: a huge number raised an unexpected error and the themes were lost too."""
    huge = "9" * 400
    (dashboard_dir / "rooms.yaml").write_text(f"title: a\nicon: mdi:sofa\nconfig: {{views: [{{a: {huge}}}]}}")
    assert await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
