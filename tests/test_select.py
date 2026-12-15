"""Select entity and administrator guard tests."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.frontend.storage import async_user_store
from homeassistant.components.select import ATTR_OPTION, SERVICE_SELECT_OPTION
from homeassistant.components.select import DOMAIN as SELECT_DOMAIN
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, MockUser

from custom_components.home_assistant_themes.const import CONF_THEME
from custom_components.home_assistant_themes.domain.errors import ThemeActivationError

from .conftest import FakeFrontend, setup_entry

LIQUID = "NTHome Liquid Glass"
ENTITY_ID = "select.home_assistant_themes_theme"


async def _select(hass: HomeAssistant, option: str, context: Context | None = None) -> None:
    await hass.services.async_call(
        SELECT_DOMAIN,
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: ENTITY_ID, ATTR_OPTION: option},
        blocking=True,
        context=context,
    )


async def test_entity_lists_the_shipped_themes(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    state = hass.states.get(ENTITY_ID)
    assert state is not None
    assert state.state == "default"
    assert state.attributes["options"][0] == "default"
    assert LIQUID in state.attributes["options"]
    registry_entry = er.async_get(hass).async_get(ENTITY_ID)
    assert registry_entry is not None
    assert registry_entry.unique_id == f"{entry.entry_id}_theme"


async def test_select_applies_and_stores_the_theme(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    await _select(hass, LIQUID)
    assert frontend.set_theme_calls[-1] == {"name": LIQUID, "name_dark": "none"}
    assert entry.options[CONF_THEME] == LIQUID
    state = hass.states.get(ENTITY_ID)
    assert state is not None
    assert state.state == LIQUID
    assert frontend.reload_calls == 1


async def test_vanished_stored_theme_shows_default(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: "Removed Theme"})
    entity = hass.data["entity_components"]["select"].get_entity(ENTITY_ID)
    assert entity.current_option == "default"


async def test_select_failure_is_a_translated_error(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    with (
        patch(
            "custom_components.home_assistant_themes.infrastructure.frontend.FrontendAdapter.async_select_theme",
            side_effect=ThemeActivationError("boom"),
        ),
        pytest.raises(HomeAssistantError),
    ):
        await _select(hass, LIQUID)
    assert entry.options[CONF_THEME] == "default"


async def test_non_admin_is_refused_and_audited(
    hass: HomeAssistant,
    frontend: FakeFrontend,
    entry: MockConfigEntry,
    hass_admin_user: MockUser,
    caplog: pytest.LogCaptureFixture,
) -> None:
    assert await setup_entry(hass, entry)
    plain_user = await hass.auth.async_create_user("Plain", group_ids=[GROUP_ID_USER])
    with pytest.raises(Unauthorized):
        await _select(hass, LIQUID, Context(user_id=plain_user.id))
    assert "Audit: theme change refused" in caplog.text
    assert entry.options[CONF_THEME] == "default"
    assert frontend.set_theme_calls[-1]["name"] == "default"


async def test_admin_is_allowed(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry, hass_admin_user: MockUser
) -> None:
    assert await setup_entry(hass, entry)
    await _select(hass, LIQUID, Context(user_id=hass_admin_user.id))
    assert entry.options[CONF_THEME] == LIQUID


async def test_unknown_user_is_refused(hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry) -> None:
    assert await setup_entry(hass, entry)
    with pytest.raises(Unauthorized):
        await _select(hass, LIQUID, Context(user_id="missing-user"))


async def test_successful_change_is_audited(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    assert await setup_entry(hass, entry)
    await _select(hass, LIQUID)
    assert f"Audit: theme changed to {LIQUID}" in caplog.text


async def test_select_overrides_a_theme_chosen_in_a_user_profile(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    """Regression: the profile theme outranks the server default, so the select must overwrite it."""
    assert await setup_entry(hass, entry)
    plain_user = await hass.auth.async_create_user("Plain", group_ids=[GROUP_ID_USER])
    store = await async_user_store(hass, plain_user.id)
    await store.async_set_item("theme", {"theme": "Some Other Theme", "dark": False})
    await _select(hass, LIQUID)
    assert store.data["theme"] == {"theme": LIQUID, "dark": False}


async def test_restart_keeps_profile_themes_chosen_after_the_selection(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    await _select(hass, LIQUID)
    plain_user = await hass.auth.async_create_user("Plain", group_ids=[GROUP_ID_USER])
    store = await async_user_store(hass, plain_user.id)
    await store.async_set_item("theme", {"theme": "Mine"})
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert store.data["theme"] == {"theme": "Mine"}


async def test_options_change_resets_profile_themes(
    hass: HomeAssistant, frontend: FakeFrontend, entry: MockConfigEntry
) -> None:
    assert await setup_entry(hass, entry)
    plain_user = await hass.auth.async_create_user("Plain", group_ids=[GROUP_ID_USER])
    store = await async_user_store(hass, plain_user.id)
    await store.async_set_item("theme", {"theme": "Mine"})
    hass.config_entries.async_update_entry(entry, options={CONF_THEME: LIQUID})
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert store.data["theme"] == {"theme": LIQUID}
