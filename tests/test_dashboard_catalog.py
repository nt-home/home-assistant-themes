"""Definition files: discovery, validation rules DSH-R01 to DSH-R07 and fault isolation (DSH-04)."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from custom_components.home_assistant_themes.domain.dashboard_validation import build_dashboard
from custom_components.home_assistant_themes.domain.errors import ThemeValidationError
from custom_components.home_assistant_themes.infrastructure.dashboard_catalog import PackagedDashboardCatalog

from .conftest import SAMPLE_DASHBOARD

VALID: dict[str, Any] = {"title": "Rooms", "icon": "mdi:sofa", "config": {"views": [{"title": "One"}]}}


def _with(**changes: object) -> dict[str, Any]:
    return {**copy.deepcopy(VALID), **changes}


def _nested(depth: int) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for _ in range(depth):
        value = {"a": value}
    return {"views": [value]}


def test_defaults_and_options() -> None:
    plain = build_dashboard("rooms", VALID)
    assert (plain.dashboard_id, plain.title, plain.icon) == ("rooms", "Rooms", "mdi:sofa")
    assert plain.show_in_sidebar and not plain.require_admin
    hidden = build_dashboard("rooms", _with(require_admin=True, show_in_sidebar=False))
    assert hidden.require_admin and not hidden.show_in_sidebar


@pytest.mark.parametrize(
    "config",
    [
        {"strategy": {"type": "original-states"}},
        {"views": [{"cards": [{"type": "entities", "entities": ["sun.sun", {"type": "divider"}]}]}]},
        {"views": [{"cards": [{"type": "gauge", "min": -1.5, "max": 10, "needle": True, "name": None}]}]},
        {"views": [{"cards": [{"type": "button", "tap_action": {"action": "navigate", "navigation_path": "/map"}}]}]},
        {"views": [{"cards": [{"type": "picture", "image": "media-source://image_upload/x"}]}]},
        {"views": [{"cards": [{"type": "markdown", "content": "Profile: {{ 7 // 2 }}, energy data: today"}]}]},
        _nested(60),
    ],
)
def test_native_content_is_accepted(config: dict[str, Any]) -> None:
    assert build_dashboard("rooms", _with(config=config)).config == config


@pytest.mark.parametrize(
    ("rule", "document"),
    [
        ("DSH-R03", None),
        ("DSH-R03", ["title"]),
        ("DSH-R03", {"title": "Rooms", "icon": "mdi:sofa"}),
        ("DSH-R03", _with(author="me")),
        ("DSH-R03", _with(title="")),
        ("DSH-R03", _with(title=" Rooms")),
        ("DSH-R03", _with(title="x" * 65)),
        ("DSH-R03", _with(title="a\nb")),
        ("DSH-R03", _with(title=5)),
        ("DSH-R03", _with(icon="hass:sofa")),
        ("DSH-R03", _with(icon=None)),
        ("DSH-R03", _with(require_admin="yes")),
        ("DSH-R03", _with(show_in_sidebar=1)),
        ("DSH-R04", _with(config=[])),
        ("DSH-R04", _with(config={})),
        ("DSH-R04", _with(config={"views": []})),
        ("DSH-R04", _with(config={"views": {"a": 1}})),
        ("DSH-R04", _with(config={"strategy": "home"})),
        ("DSH-R04", _with(config={"views": [{}], "strategy": {"type": "home"}})),
        ("DSH-R04", _with(config={"views": [{}], "resources": []})),
        ("DSH-R05", _with(config={"strategy": {"type": "custom:mine"}})),
        ("DSH-R06", _with(config={"views": [{"background": "url('//evil.invalid')"}]})),
        ("DSH-R07", _with(config={"views": [{True: "on"}]})),
        ("DSH-R07", _with(config={"views": [{"a": float("nan")}]})),
        ("DSH-R07", _with(config={"views": [{"a": float("inf")}]})),
        ("DSH-R07", _with(config={"views": [{"a": 2**60}]})),
        ("DSH-R07", _with(config={"views": [{"a": b"x"}]})),
        ("DSH-R07", _with(config={"views": [{"a": "\ud800"}]})),
        ("DSH-R07", _with(config=_nested(70))),
    ],
)
def test_each_rule_refuses_its_broken_definition(rule: str, document: object) -> None:
    with pytest.raises(ThemeValidationError) as err:
        build_dashboard("rooms", document)
    assert err.value.rule_id == rule


def test_file_name_must_be_a_safe_identifier() -> None:
    with pytest.raises(ThemeValidationError, match="TH-019"):
        build_dashboard("Rooms-1", VALID)


def test_a_new_file_is_offered_without_a_code_change(tmp_path: Path) -> None:
    catalog = PackagedDashboardCatalog(tmp_path)
    assert catalog.list_dashboards() == ()
    (tmp_path / "rooms.yaml").write_text(SAMPLE_DASHBOARD.format(title="Rooms"))
    (tmp_path / "energy.yaml").write_text(SAMPLE_DASHBOARD.format(title="Energy"))
    (tmp_path / "._rooms.yaml").write_bytes(b"\x00")
    assert [item.dashboard_id for item in catalog.list_dashboards()] == ["energy", "rooms"]


def test_a_missing_folder_offers_nothing(tmp_path: Path) -> None:
    assert PackagedDashboardCatalog(tmp_path / "missing").list_dashboards() == ()


@pytest.mark.parametrize(
    ("content", "rule"),
    [
        (b"\xff\xfe", "TH-001"),
        (b"title: !secret x", "TH-001"),
        (b"[" * 5000, "TH-001"),
        (b"title: a\ntitle: b", "TR-VAL-03"),
        (b"title: &a x\nicon: *a", "TR-VAL-03"),
        (b"#" * (256 * 1024 + 1), "PF-001"),
        (b"", "DSH-R03"),
        (b"title: a", "DSH-R03"),
        (b"title: !!int ''", "TH-001"),
        (b"title: !!bool x", "TH-001"),
        (b"title: !!timestamp x", "TH-001"),
        (b"title: a\nicon: mdi:sofa\nconfig: {views: [{a: " + b"9" * 400 + b"}]}", "DSH-R07"),
    ],
)
def test_an_invalid_file_is_reported_and_does_not_affect_the_others(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, content: bytes, rule: str
) -> None:
    (tmp_path / "broken.yaml").write_bytes(content)
    (tmp_path / "rooms.yaml").write_text(SAMPLE_DASHBOARD.format(title="Rooms"))
    assert [item.dashboard_id for item in PackagedDashboardCatalog(tmp_path).list_dashboards()] == ["rooms"]
    assert f"{rule} broken" in caplog.text
    assert str(tmp_path) not in caplog.text
