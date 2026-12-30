"""Performance budgets (marker ``perf``): PF-001 size and PF-006 load time."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from custom_components.home_assistant_themes.domain.errors import ThemeValidationError
from custom_components.home_assistant_themes.domain.limits import MAX_FILE_BYTES
from custom_components.home_assistant_themes.domain.validation import validate_themes
from custom_components.home_assistant_themes.infrastructure.catalog import PackagedThemeCatalog
from custom_components.home_assistant_themes.infrastructure.dashboard_catalog import PackagedDashboardCatalog

from .conftest import SAMPLE_DASHBOARD

pytestmark = pytest.mark.perf

PACKAGED = Path(__file__).resolve().parent.parent / "custom_components" / "home_assistant_themes" / "themes"
LOAD_BUDGET_SECONDS = 2.0


def test_every_packaged_file_is_within_the_size_budget() -> None:
    for path in PACKAGED.glob("*.yaml"):
        if not path.name.startswith("._"):
            assert path.stat().st_size <= MAX_FILE_BYTES


def test_catalog_loads_within_the_time_budget() -> None:
    started = time.perf_counter()
    PackagedThemeCatalog(PACKAGED).list_packs()
    assert time.perf_counter() - started < LOAD_BUDGET_SECONDS


def test_fifty_dashboards_load_within_the_time_budget(tmp_path: Path) -> None:
    """DSH-NF-01."""
    for number in range(50):
        (tmp_path / f"board_{number}.yaml").write_text(SAMPLE_DASHBOARD.format(title=f"Board {number}"))
    started = time.perf_counter()
    assert len(PackagedDashboardCatalog(tmp_path).list_dashboards()) == 50
    assert time.perf_counter() - started < LOAD_BUDGET_SECONDS


def test_malformed_url_is_rejected_without_backtracking() -> None:
    modes = {"light": {"app-theme-color": "#fff"}, "dark": {"app-theme-color": "#000"}}
    started = time.perf_counter()
    with pytest.raises(ThemeValidationError):
        validate_themes({"Slow": {"a-b": "url(" + " " * 4000, "modes": modes}}, 100)
    assert time.perf_counter() - started < LOAD_BUDGET_SECONDS
