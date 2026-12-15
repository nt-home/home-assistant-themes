"""Performance budgets (marker ``perf``): PF-001 size and PF-006 load time."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from custom_components.home_assistant_themes.domain.limits import MAX_FILE_BYTES
from custom_components.home_assistant_themes.infrastructure.catalog import PackagedThemeCatalog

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
