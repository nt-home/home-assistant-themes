"""Manager rules and the frontend adapter."""

from __future__ import annotations

from unittest.mock import patch

import pytest
import yaml
from homeassistant.components import frontend as real_frontend
from homeassistant.components.frontend import DATA_THEMES
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError

from custom_components.home_assistant_themes.application.factory import create_manager
from custom_components.home_assistant_themes.domain.errors import ThemeActivationError, ThemeSelectionError
from custom_components.home_assistant_themes.infrastructure.frontend import FrontendAdapter

from .conftest import FakeFrontend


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
    with patch.object(real_frontend, "async_hass_config_yaml", return_value={"frontend": {"themes": themes}}):
        await manager.async_install()
        assert set(themes) <= set(hass.data[DATA_THEMES])
        await manager.async_select("NTHome Liquid Glass")
        assert hass.data[real_frontend.DATA_DEFAULT_THEME] == "NTHome Liquid Glass"
        assert hass.data[real_frontend.DATA_DEFAULT_DARK_THEME] is None
        await manager.async_select("default")
        assert hass.data[real_frontend.DATA_DEFAULT_THEME] == "default"
        with pytest.raises(ThemeSelectionError):
            await manager.async_select("Not Mine")
