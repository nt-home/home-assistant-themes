"""Shared fixtures: a fake ``frontend`` that reads the themes folder like Home Assistant does."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import yaml
from homeassistant.components.frontend import (
    DATA_DEFAULT_DARK_THEME,
    DATA_DEFAULT_THEME,
    DATA_EXTRA_MODULE_URL,
    DATA_THEMES,
    UrlManager,
)
from homeassistant.components.frontend.helpers import THEME_SCHEMA
from homeassistant.components.lovelace import LOVELACE_DATA, LovelaceData
from homeassistant.core import HomeAssistant, ServiceCall
from pytest_homeassistant.common import MockConfigEntry

from custom_components.home_assistant_themes.const import CONF_THEME, DOMAIN


@pytest.fixture
def hass_config_dir(hass_tmp_config_dir: str) -> str:
    """Give each test its own configuration folder, because the integration installs theme files there."""
    return hass_tmp_config_dir


class FakeFrontend:
    """Records frontend service calls and simulates ``!include_dir_merge_named``."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.set_theme_calls: list[dict[str, Any]] = []
        self.reload_calls = 0
        self.include_enabled = True
        self.http = MagicMock()
        self.http.async_register_static_paths = AsyncMock()

    def _read_themes(self) -> dict[str, Any]:
        merged: dict[str, Any] = {}
        root = Path(self.hass.config.path("themes"))
        for file in sorted(root.rglob("*.yaml")):
            merged.update(yaml.safe_load(file.read_text(encoding="utf-8")))
        return {name: THEME_SCHEMA(theme) for name, theme in merged.items()}

    async def _reload(self, call: ServiceCall) -> None:
        self.reload_calls += 1
        loaded = await self.hass.async_add_executor_job(self._read_themes) if self.include_enabled else {}
        self.hass.data[DATA_THEMES] = loaded

    async def _set_theme(self, call: ServiceCall) -> None:
        self.set_theme_calls.append(dict(call.data))
        self.hass.data[DATA_DEFAULT_THEME] = call.data["name"]
        self.hass.data[DATA_DEFAULT_DARK_THEME] = None


@pytest.fixture
def frontend(hass: HomeAssistant) -> Generator[FakeFrontend]:
    """Provide the fake frontend services and mark the dependency as loaded."""
    fake = FakeFrontend(hass)
    hass.data[DATA_THEMES] = {}
    hass.data[DATA_DEFAULT_THEME] = "default"
    hass.data[DATA_DEFAULT_DARK_THEME] = None
    hass.data[DATA_EXTRA_MODULE_URL] = UrlManager(lambda *_: None, [])
    hass.http = fake.http
    hass.config.components.add("frontend")
    hass.config.components.add("lovelace")
    hass.data[LOVELACE_DATA] = LovelaceData("storage", {}, MagicMock(), {})
    hass.services.async_register("frontend", "reload_themes", fake._reload)
    hass.services.async_register("frontend", "set_theme", fake._set_theme)
    with patch("homeassistant.components.frontend.async_setup", return_value=True):
        yield fake


DASHBOARDS_DIR = "custom_components.home_assistant_themes.application.factory.PACKAGED_DASHBOARDS_DIR_NAME"
SAMPLE_DASHBOARD = """title: {title}
icon: mdi:sofa
config:
  views:
    - title: Rooms
      type: sections
      sections:
        - type: grid
          cards:
            - type: heading
              heading: Rooms
"""


@pytest.fixture
def dashboard_dir(tmp_path: Path) -> Generator[Path]:
    """Offer the dashboards ``rooms`` and ``energy_overview`` from a folder that a test may change."""
    folder = tmp_path / "packaged_dashboards"
    folder.mkdir()
    (folder / "rooms.yaml").write_text(SAMPLE_DASHBOARD.format(title="Rooms"), encoding="utf-8")
    (folder / "energy_overview.yaml").write_text(SAMPLE_DASHBOARD.format(title="Energy"), encoding="utf-8")
    with patch(DASHBOARDS_DIR, str(folder)):
        yield folder


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    """Return a config entry that is added but not set up."""
    config_entry = MockConfigEntry(
        domain=DOMAIN, title="Home Assistant Themes", data={}, options={CONF_THEME: "default"}
    )
    config_entry.add_to_hass(hass)
    return config_entry


async def setup_entry(hass: HomeAssistant, config_entry: MockConfigEntry) -> bool:
    """Set up the entry through Home Assistant and wait until it settles."""
    result = await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return result
