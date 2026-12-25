"""The optional Security dashboard: sidebar entry, configuration, script and lifecycle."""

from __future__ import annotations

import json

import pytest
from homeassistant.components.frontend import (
    DATA_EXTRA_MODULE_URL,
    DATA_PANELS,
    async_panel_exists,
    async_register_built_in_panel,
)
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_LOVELACE_UPDATED
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.json import json_bytes
from pytest_homeassistant.common import MockConfigEntry, async_capture_events

from custom_components.home_assistant_themes.application.factory import create_security_dashboard
from custom_components.home_assistant_themes.const import (
    CONF_SECURITY_DASHBOARD,
    CONF_SECURITY_LABELS,
    CONF_THEME,
    DOMAIN,
)
from custom_components.home_assistant_themes.domain.errors import DashboardError

from .conftest import FakeFrontend, setup_entry

URL_PATH = "nthome-security"


def _enable(hass: HomeAssistant, entry: MockConfigEntry, labels: list[str] | None = None) -> None:
    options = {**entry.options, CONF_SECURITY_DASHBOARD: True, CONF_SECURITY_LABELS: labels or []}
    hass.config_entries.async_update_entry(entry, options=options)


def _dashboard_scripts(hass: HomeAssistant) -> list[str]:
    return [url for url in hass.data[DATA_EXTRA_MODULE_URL].urls if "security-dashboard.js" in url]


def _assert_absent(hass: HomeAssistant) -> None:
    assert not async_panel_exists(hass, URL_PATH)
    assert URL_PATH not in hass.data[LOVELACE_DATA].dashboards


async def test_dashboard_is_off_by_default(hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    _assert_absent(hass)
    # Regression: a page that was open before the dashboard was switched on never loaded a script added later.
    assert len(_dashboard_scripts(hass)) == 1


async def test_entry_of_an_older_version_loads_without_the_dashboard(
    hass: HomeAssistant, frontend: FakeFrontend
) -> None:
    old = MockConfigEntry(domain=DOMAIN, options={CONF_THEME: "default"}, version=1, minor_version=0)
    old.add_to_hass(hass)
    assert await setup_entry(hass, old)
    assert old.state is ConfigEntryState.LOADED
    _assert_absent(hass)


async def test_enabled_dashboard_is_a_native_sidebar_entry(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    _enable(hass, entry)
    assert await setup_entry(hass, entry)
    panel = hass.data[DATA_PANELS][URL_PATH].to_response()
    assert panel["component_name"] == "lovelace"
    assert panel["title"] == "security"
    assert panel["config"] == {"mode": "yaml"}
    # These three let every user see the entry and hide it in the sidebar settings.
    assert panel["show_in_sidebar"] is True
    assert panel["default_visible"] is True
    assert panel["require_admin"] is False
    assert len(_dashboard_scripts(hass)) == 1


async def test_dashboard_has_exactly_one_view_with_the_chosen_labels(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    _enable(hass, entry, ["cctv"])
    assert await setup_entry(hass, entry)
    dashboard = hass.data[LOVELACE_DATA].dashboards[URL_PATH]
    expected = {"views": [{"strategy": {"type": "custom:nthome-security", "labels": ["cctv"]}}]}
    assert await dashboard.async_load(False) == expected
    assert json.loads(json_bytes(await dashboard.async_json(False))) == expected
    assert await dashboard.async_get_info() == {"mode": "yaml", "views": 1}
    assert dashboard.config["title"] == "Security"
    with pytest.raises(HomeAssistantError):
        await dashboard.async_save({})


async def test_switching_off_removes_every_trace(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    _enable(hass, entry)
    assert await setup_entry(hass, entry)
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_SECURITY_DASHBOARD: False})
    assert await hass.config_entries.async_reload(entry.entry_id)
    _assert_absent(hass)


async def test_removing_the_integration_removes_the_dashboard(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    _enable(hass, entry)
    assert await setup_entry(hass, entry)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    _assert_absent(hass)
    assert _dashboard_scripts(hass) == []


async def test_reload_updates_open_pages(hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry) -> None:
    _enable(hass, entry)
    assert await setup_entry(hass, entry)
    events = async_capture_events(hass, EVENT_LOVELACE_UPDATED)
    _enable(hass, entry, ["cctv"])
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert [event.data for event in events] == [{"url_path": URL_PATH}]
    assert len(_dashboard_scripts(hass)) == 1


async def test_an_address_in_use_is_left_alone(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    async_register_built_in_panel(hass, "iframe", "Mine", frontend_url_path=URL_PATH)
    _enable(hass, entry)
    assert await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert "Security dashboard could not be added" in caplog.text
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert hass.data[DATA_PANELS][URL_PATH].sidebar_title == "Mine"


async def test_dashboard_needs_the_served_script(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    with pytest.raises(DashboardError):
        create_security_dashboard(hass).show(())
    _assert_absent(hass)


async def test_hiding_twice_is_harmless(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    dashboard = create_security_dashboard(hass)
    dashboard.hide()
    dashboard.hide()
    _assert_absent(hass)
