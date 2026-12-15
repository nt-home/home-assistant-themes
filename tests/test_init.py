"""End-to-end setup, unload and removal with a fake frontend."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.home_assistant_themes.const import CONF_THEME, DOMAIN, ISSUE_THEMES_NOT_LOADED
from custom_components.home_assistant_themes.domain.errors import (
    ThemeActivationError,
    ThemeStorageError,
    ThemeValidationError,
)

from .conftest import FakeFrontend, setup_entry

LIQUID = "NTHome Liquid Glass"


def _installed(hass: HomeAssistant) -> Path:
    return Path(hass.config.path("themes", DOMAIN, "liquid_glass.yaml"))


async def test_setup_installs_files_reloads_and_selects_default(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert _installed(hass).is_file()
    assert frontend.reload_calls == 1
    assert {LIQUID, f"{LIQUID} Contrast"} <= set(hass.data["frontend_themes"])
    assert frontend.set_theme_calls == [{"name": "default", "name_dark": "none"}]
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_THEMES_NOT_LOADED) is None


async def test_setup_applies_the_stored_theme(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: LIQUID})
    assert await setup_entry(hass, entry)
    assert frontend.set_theme_calls == [{"name": LIQUID, "name_dark": "none"}]


async def test_vanished_stored_theme_falls_back_to_default(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: "Removed Theme"})
    assert await setup_entry(hass, entry)
    assert frontend.set_theme_calls == [{"name": "default", "name_dark": "none"}]


async def test_missing_include_raises_issue_and_skips_selection(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    frontend.include_enabled = False
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: LIQUID})
    assert await setup_entry(hass, entry)
    assert frontend.set_theme_calls == []
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_THEMES_NOT_LOADED) is not None
    frontend.include_enabled = True
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_THEMES_NOT_LOADED) is None


async def test_unload_keeps_installed_files(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED
    assert _installed(hass).is_file()


async def test_remove_deletes_files_and_reloads(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not _installed(hass).exists()
    assert frontend.reload_calls == 2
    assert "frontend_themes" in hass.data
    assert not (set(hass.data["frontend_themes"]) & {LIQUID})


async def test_remove_survives_a_storage_error(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    with patch(
        "custom_components.home_assistant_themes.infrastructure.store.DirectoryThemeStore.remove_all",
        side_effect=ThemeStorageError("boom"),
    ):
        assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()


async def test_invalid_packaged_theme_is_a_permanent_error(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    with patch(
        "custom_components.home_assistant_themes.infrastructure.catalog.PackagedThemeCatalog.list_packs",
        side_effect=ThemeValidationError("TH-001", "x", "bad"),
    ):
        assert not await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_ERROR


async def test_unwritable_folder_retries_setup(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    with patch(
        "custom_components.home_assistant_themes.infrastructure.store.DirectoryThemeStore.install",
        side_effect=ThemeStorageError("boom"),
    ):
        assert not await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_frontend_reload_failure_retries_setup(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    with patch(
        "custom_components.home_assistant_themes.infrastructure.frontend.FrontendAdapter.async_reload_themes",
        side_effect=ThemeActivationError("boom"),
    ):
        assert not await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_selection_failure_retries_setup(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    with patch(
        "custom_components.home_assistant_themes.infrastructure.frontend.FrontendAdapter.async_select_theme",
        side_effect=ThemeActivationError("boom"),
    ):
        assert not await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_loads_bridge_and_unload_removes_it(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    assert hass.data["frontend_extra_module_url"].urls
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert not hass.data["frontend_extra_module_url"].urls


async def test_failed_unload_keeps_the_bridge(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    with patch.object(hass.config_entries, "async_unload_platforms", return_value=False):
        assert not await hass.config_entries.async_unload(entry.entry_id)
    assert hass.data["frontend_extra_module_url"].urls


async def test_failed_setup_does_not_leave_the_bridge(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    with patch(
        "custom_components.home_assistant_themes.infrastructure.frontend.FrontendAdapter.async_select_theme",
        side_effect=ThemeActivationError("boom"),
    ):
        assert not await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert not hass.data["frontend_extra_module_url"].urls


async def test_setup_survives_a_bridge_registration_failure(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    with patch(
        "custom_components.home_assistant_themes.infrastructure.frontend.FrontendAdapter.async_register_iframe_bridge",
        side_effect=ThemeActivationError("boom"),
    ):
        assert await setup_entry(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
