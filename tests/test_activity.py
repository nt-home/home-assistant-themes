"""Changes reach Activity, the audit log and automations exactly once (DSH-02 and DSH-03)."""

from __future__ import annotations

import asyncio
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.components.frontend import async_register_built_in_panel
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import Context, Event, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry, MockUser, async_capture_events

from custom_components.home_assistant_themes.const import CONF_DASHBOARDS, CONF_THEME, DOMAIN, EVENT_INTERFACE_CHANGED
from custom_components.home_assistant_themes.logbook import async_describe_events

from .conftest import FakeFrontend, setup_entry

LIQUID = "NTHome Liquid Glass"
SWITCH = "switch.home_assistant_themes_rooms_dashboard"
SELECT = "select.home_assistant_themes_theme"
ROOMS_DATA = {"dashboard": "rooms", "title": "Rooms", "url_path": "nthome-rooms"}

pytestmark = pytest.mark.usefixtures("frontend", "dashboard_dir")


def _data(events: list[Event[Any]]) -> list[dict[str, Any]]:
    return [{key: value for key, value in event.data.items() if key != "device_id"} for event in events]


async def _switch(hass: HomeAssistant, action: str, context: Context | None = None) -> None:
    await hass.services.async_call("switch", action, {"entity_id": SWITCH}, blocking=True, context=context)


async def _select(hass: HomeAssistant, option: str) -> None:
    await hass.services.async_call("select", "select_option", {"entity_id": SELECT, "option": option}, blocking=True)


async def _submit(hass: HomeAssistant, entry: MockConfigEntry, theme: str, dashboards: list[str]) -> None:
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_THEME: theme, CONF_DASHBOARDS: {"enabled": dashboards}}
    )
    await hass.async_block_till_done()


async def test_switch_change_is_recorded_once_with_user_and_device(
    hass: HomeAssistant, entry: MockConfigEntry, hass_admin_user: MockUser, caplog: pytest.LogCaptureFixture
) -> None:
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    await _switch(hass, "turn_on", Context(user_id=hass_admin_user.id))
    await _switch(hass, "turn_on")
    assert _data(events) == [{"type": "dashboard_enabled", **ROOMS_DATA}]
    (device,) = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    assert events[0].data["device_id"] == device.id
    assert "deprecated" not in caplog.text
    assert events[0].context.user_id == hass_admin_user.id
    assert "Audit: dashboard rooms enabled (source: user)" in caplog.text
    await _switch(hass, "turn_off")
    await _switch(hass, "turn_off")
    assert _data(events)[1:] == [{"type": "dashboard_disabled", **ROOMS_DATA}]
    assert "Audit: dashboard rooms disabled (source: system)" in caplog.text


async def test_options_form_records_each_difference(
    hass: HomeAssistant, entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    assert await setup_entry(hass, entry)
    await _switch(hass, "turn_on")
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    await _submit(hass, entry, LIQUID, ["energy_overview"])
    assert _data(events) == [
        {"type": "theme_changed", "theme": LIQUID, "previous_theme": "default"},
        {"type": "dashboard_disabled", **ROOMS_DATA},
        {
            "type": "dashboard_enabled",
            "dashboard": "energy_overview",
            "title": "Energy",
            "url_path": "nthome-energy-overview",
        },
    ]
    assert f"Audit: theme changed to {LIQUID} (source: settings)" in caplog.text
    events.clear()
    await _submit(hass, entry, LIQUID, ["energy_overview"])
    assert events == []


async def test_reconfigure_and_select_record_the_theme(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    await _select(hass, LIQUID)
    await _select(hass, LIQUID)
    result = await entry.start_reconfigure_flow(hass)
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_THEME: "default"})
    await hass.async_block_till_done()
    assert _data(events) == [
        {"type": "theme_changed", "theme": LIQUID, "previous_theme": "default"},
        {"type": "theme_changed", "theme": "default", "previous_theme": LIQUID},
    ]


async def test_start_and_reload_record_nothing(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: LIQUID, CONF_DASHBOARDS: ["rooms"]})
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    assert await setup_entry(hass, entry)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert events == []


async def test_first_setup_records_the_chosen_theme(hass: HomeAssistant) -> None:
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_THEME: LIQUID})
    await hass.async_block_till_done()
    assert _data(events) == [{"type": "theme_changed", "theme": LIQUID, "previous_theme": "default"}]


async def test_removal_records_the_return_to_the_standard_interface(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: LIQUID, CONF_DASHBOARDS: ["rooms"]})
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert _data(events) == [
        {"type": "theme_changed", "theme": "default", "previous_theme": LIQUID},
        {"type": "dashboard_disabled", **ROOMS_DATA},
    ]


async def test_failed_change_is_not_recorded(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    async_register_built_in_panel(hass, "lovelace", frontend_url_path="nthome-rooms")
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    with pytest.raises(HomeAssistantError):
        await _switch(hass, "turn_on")
    await _submit(hass, entry, "default", ["rooms"])
    assert events == []


async def test_theme_that_was_not_applied_is_not_recorded(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    frontend.include_enabled = False
    await _submit(hass, entry, LIQUID, [])
    assert events == []
    frontend.include_enabled = True
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert _data(events) == [{"type": "theme_changed", "theme": LIQUID, "previous_theme": "default"}]


async def test_change_is_recorded_when_the_theme_could_not_be_applied_at_start(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    """Regression: with the themes folder not included at start, the next change was lost."""
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: LIQUID})
    frontend.include_enabled = False
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    await _select(hass, "default")
    assert _data(events) == [{"type": "theme_changed", "theme": "default", "previous_theme": LIQUID}]


async def test_selection_that_outlives_the_entry_is_recorded_by_the_next_setup(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """Regression: the select read the runtime data of an entry that was unloaded meanwhile."""
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: "default", CONF_DASHBOARDS: ["rooms"]})
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_INTERFACE_CHANGED)
    started, proceed = asyncio.Event(), asyncio.Event()

    async def slow_select(*args: Any, **kwargs: Any) -> None:
        started.set()
        await proceed.wait()

    with patch.object(entry.runtime_data.themes.__class__, "async_select", slow_select):
        call = hass.async_create_task(_select(hass, LIQUID))
        await started.wait()
        assert await hass.config_entries.async_unload(entry.entry_id)
        proceed.set()
        await call
    assert events == []
    assert await setup_entry(hass, entry)
    assert _data(events) == [{"type": "theme_changed", "theme": LIQUID, "previous_theme": "default"}]


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({"type": "theme_changed", "theme": LIQUID}, f"changed the theme to {LIQUID}"),
        ({"type": "theme_changed", "theme": "default"}, "changed the theme to Home Assistant default"),
        ({"type": "dashboard_enabled", "title": "Rooms"}, "enabled the dashboard Rooms"),
        ({"type": "dashboard_disabled", "title": "Rooms"}, "disabled the dashboard Rooms"),
        ({}, "reported an unknown change"),
    ],
)
async def test_activity_names_the_change(hass: HomeAssistant, data: dict[str, str], message: str) -> None:
    described: dict[str, Any] = {}
    async_describe_events(hass, lambda domain, event, describe: described.update({event: (domain, describe)}))
    domain, describe = described[EVENT_INTERFACE_CHANGED]
    entry = describe(Event(EVENT_INTERFACE_CHANGED, data))
    assert domain == DOMAIN
    assert (entry["name"], entry["message"]) == ("Home Assistant Themes", message)
    assert entry["icon"].startswith("mdi:")


@pytest.mark.parametrize(
    ("trigger", "options", "runs"),
    [
        ("dashboard_enabled", None, ["rooms enabled"]),
        ("dashboard_enabled", {"dashboard": "rooms"}, ["rooms enabled"]),
        ("dashboard_enabled", {"dashboard": ["energy_overview"]}, []),
        ("dashboard_disabled", {}, ["rooms disabled"]),
        ("theme_changed", None, [f"{LIQUID} from default"]),
        ("theme_changed", {"theme": [LIQUID]}, [f"{LIQUID} from default"]),
        ("theme_changed", {"theme": ["default"]}, []),
    ],
)
async def test_automation_triggers(
    hass: HomeAssistant, entry: MockConfigEntry, trigger: str, options: dict[str, Any] | None, runs: list[str]
) -> None:
    assert await setup_entry(hass, entry)
    calls = async_capture_events(hass, "test_run")
    text = {
        "dashboard_enabled": "{{ trigger.dashboard }} enabled",
        "dashboard_disabled": "{{ trigger.dashboard }} disabled",
        "theme_changed": "{{ trigger.theme }} from {{ trigger.previous_theme }}",
    }[trigger]
    config = {"trigger": f"{DOMAIN}.{trigger}"} | ({} if options is None else {"options": options})
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "alias": "Watch",
                "triggers": [config],
                "actions": [{"event": "test_run", "event_data": {"text": text}}],
            }
        },
    )
    await hass.async_block_till_done()
    assert hass.states.get("automation.watch").state == "on"
    await _switch(hass, "turn_on")
    await _switch(hass, "turn_off")
    await _select(hass, LIQUID)
    await hass.async_block_till_done()
    assert [call.data["text"] for call in calls] == runs


async def test_trigger_refuses_unknown_options(
    hass: HomeAssistant, entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    assert await setup_entry(hass, entry)
    await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "alias": "Broken",
                "triggers": [{"trigger": f"{DOMAIN}.theme_changed", "options": {"colour": "red"}}],
                "actions": [],
            }
        },
    )
    await hass.async_block_till_done()
    assert hass.states.get("automation.broken").state == "unavailable"
