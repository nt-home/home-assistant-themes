"""Manager rules and the frontend adapter."""

from __future__ import annotations

from unittest.mock import patch

import pytest
import yaml
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components import frontend as real_frontend
from homeassistant.components.frontend import DATA_THEMES, services
from homeassistant.components.frontend.storage import async_user_store
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError

from custom_components.home_assistant_themes.application.factory import create_manager
from custom_components.home_assistant_themes.const import SCRIPT_FILE_NAMES
from custom_components.home_assistant_themes.domain.errors import ThemeActivationError, ThemeSelectionError
from custom_components.home_assistant_themes.infrastructure.frontend import FrontendAdapter

from .conftest import FakeFrontend


async def test_create_manager_does_no_filesystem_resolution_on_the_event_loop(hass: HomeAssistant) -> None:
    with patch("pathlib.Path.resolve", side_effect=AssertionError("blocking call on the event loop")):
        manager = create_manager(hass)
    assert manager.choices == ("default",)


async def test_choices_start_with_default_and_list_shipped_themes(hass: HomeAssistant) -> None:
    manager = create_manager(hass)
    assert manager.choices == ("default",)
    await manager.async_load()
    assert manager.choices[0] == "default"
    assert "NTHome Liquid Glass" in manager.choices
    assert manager.packs[0].pack_id == "liquid_glass"


async def test_select_rejects_unknown_theme(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    manager = create_manager(hass)
    await manager.async_install()
    with pytest.raises(ThemeSelectionError):
        await manager.async_select("Not Mine")
    assert frontend.set_theme_calls == []


async def test_select_rejects_theme_the_frontend_has_not_loaded(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    frontend.include_enabled = False
    manager = create_manager(hass)
    assert await manager.async_install() == frozenset(manager.theme_names)
    with pytest.raises(ThemeActivationError):
        await manager.async_select("NTHome Liquid Glass")


async def test_adapter_translates_service_errors(hass: HomeAssistant) -> None:
    async def refuse(call: ServiceCall) -> None:
        raise HomeAssistantError("refused")

    hass.services.async_register("frontend", "reload_themes", refuse)
    hass.services.async_register("frontend", "set_theme", refuse)
    adapter = FrontendAdapter(hass)
    with pytest.raises(ThemeActivationError):
        await adapter.async_reload_themes()
    with pytest.raises(ThemeActivationError):
        await adapter.async_select_theme("default")


async def test_adapter_reports_loaded_names(hass: HomeAssistant) -> None:
    hass.data[DATA_THEMES] = {"One": {}}
    assert FrontendAdapter(hass).loaded_theme_names() == frozenset({"One"})


async def test_real_frontend_services_accept_what_the_adapter_sends(hass: HomeAssistant) -> None:
    """Drive the genuine ``frontend`` theme services, not the fake, through the manager."""
    manager = create_manager(hass)
    packs = await manager.async_load()
    themes = {name: yaml.safe_load(pack.text)[name] for pack in packs for name in pack.theme_names}
    await real_frontend._async_setup_themes(hass, {})
    services.async_setup_services(hass)
    with patch.object(services, "async_hass_config_yaml", return_value={"frontend": {"themes": themes}}):
        await manager.async_install()
        assert set(themes) <= set(hass.data[DATA_THEMES])
        await manager.async_select("NTHome Liquid Glass")
        assert hass.data[real_frontend.DATA_DEFAULT_THEME] == "NTHome Liquid Glass"
        assert hass.data[real_frontend.DATA_DEFAULT_DARK_THEME] is None
        await manager.async_select("default")
        assert hass.data[real_frontend.DATA_DEFAULT_THEME] == "default"
        with pytest.raises(ThemeSelectionError):
            await manager.async_select("Not Mine")


async def _saved_theme(hass: HomeAssistant, user_id: str) -> object:
    return (await async_user_store(hass, user_id)).data.get("theme")


async def test_select_shows_the_theme_in_every_profile(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    """A theme saved in a profile outranks the server default, so selecting must overwrite it."""
    personal = await hass.auth.async_create_user("Personal", group_ids=[GROUP_ID_USER])
    untouched = await hass.auth.async_create_user("Untouched", group_ids=[GROUP_ID_USER])
    following = await hass.auth.async_create_user("Following", group_ids=[GROUP_ID_USER])
    inactive = await hass.auth.async_create_user("Inactive", group_ids=[GROUP_ID_USER])
    await hass.auth.async_update_user(inactive, is_active=False)
    await (await async_user_store(hass, personal.id)).async_set_item(
        "theme", {"theme": "Other", "dark": True, "primaryColor": "#112233", "accentColor": "#445566"}
    )
    await (await async_user_store(hass, following.id)).async_set_item("theme", {"theme": "NTHome Liquid Glass"})
    await (await async_user_store(hass, inactive.id)).async_set_item("theme", {"theme": "Other"})
    manager = create_manager(hass)
    await manager.async_install()

    await manager.async_select("NTHome Liquid Glass")

    assert await _saved_theme(hass, personal.id) == {"theme": "NTHome Liquid Glass", "dark": True}
    assert await _saved_theme(hass, untouched.id) == {"theme": "NTHome Liquid Glass"}
    assert await _saved_theme(hass, following.id) == {"theme": "NTHome Liquid Glass"}
    assert await _saved_theme(hass, inactive.id) == {"theme": "Other"}


async def test_keep_user_themes_leaves_profiles_alone(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    personal = await hass.auth.async_create_user("Personal", group_ids=[GROUP_ID_USER])
    await (await async_user_store(hass, personal.id)).async_set_item("theme", {"theme": "Other"})
    manager = create_manager(hass)
    await manager.async_install()
    await manager.async_select("NTHome Liquid Glass", keep_user_themes=True)
    assert await _saved_theme(hass, personal.id) == {"theme": "Other"}


async def test_user_theme_reset_failure_is_an_activation_error(hass: HomeAssistant) -> None:
    await hass.auth.async_create_user("Personal", group_ids=[GROUP_ID_USER])
    adapter = FrontendAdapter(hass)
    with (
        patch(
            "custom_components.home_assistant_themes.infrastructure.frontend.async_user_store",
            side_effect=OSError("disk full"),
        ),
        pytest.raises(ThemeActivationError),
    ):
        await adapter.async_sync_user_themes("NTHome Liquid Glass")


async def test_adapter_knows_the_server_theme(hass: HomeAssistant) -> None:
    adapter = FrontendAdapter(hass)
    hass.data[real_frontend.DATA_DEFAULT_THEME] = "One"
    hass.data[real_frontend.DATA_DEFAULT_DARK_THEME] = None
    assert adapter.is_server_theme("One")
    assert not adapter.is_server_theme("Two")
    hass.data[real_frontend.DATA_DEFAULT_DARK_THEME] = "Two"
    assert not adapter.is_server_theme("One")


async def test_scripts_are_served_once_and_loaded_as_versioned_modules(
    hass: HomeAssistant, frontend: FakeFrontend
) -> None:
    adapter = FrontendAdapter(hass)
    await adapter.async_register_scripts()
    await adapter.async_register_scripts()
    frontend.http.async_register_static_paths.assert_awaited_once()
    configs = frontend.http.async_register_static_paths.await_args.args[0]
    assert [config.url_path for config in configs] == [
        "/home_assistant_themes/app-theme.js",
        "/home_assistant_themes/iframe-theme.js",
        "/home_assistant_themes/theme-fonts.js",
        "/home_assistant_themes/security-dashboard.js",
    ]
    urls = hass.data[real_frontend.DATA_EXTRA_MODULE_URL].urls
    assert len(urls) == len(configs)
    for config in configs:
        assert config.path.endswith(config.url_path.replace("home_assistant_themes", "frontend"))
        assert any(url.startswith(config.url_path + "?v=") for url in urls)


async def test_scripts_are_removed_from_the_frontend_on_disable(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    manager = create_manager(hass)
    real_frontend.add_extra_js_url(hass, "/other-module.js")
    await manager.async_enable_scripts()
    assert len(hass.data[real_frontend.DATA_EXTRA_MODULE_URL].urls) == len(SCRIPT_FILE_NAMES) + 1
    manager.disable_scripts()
    assert hass.data[real_frontend.DATA_EXTRA_MODULE_URL].urls == {"/other-module.js"}


async def test_script_registration_failure_is_translated(hass: HomeAssistant, frontend: FakeFrontend) -> None:
    frontend.http.async_register_static_paths.side_effect = RuntimeError("duplicate route")
    with pytest.raises(ThemeActivationError):
        await FrontendAdapter(hass).async_register_scripts()
