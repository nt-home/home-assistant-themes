"""Validation rule tests: one broken fixture per rule (SEC-014)."""

from __future__ import annotations

import copy
import datetime
from typing import Any

import pytest

from custom_components.home_assistant_themes.domain.errors import ThemeValidationError
from custom_components.home_assistant_themes.domain.validation import (
    PRIMARY_STEPS,
    validate_pack_id,
    validate_theme_name,
    validate_themes,
)


def _valid() -> dict[str, Any]:
    return {
        "Test Theme": {
            "primary-color": "#112233",
            "state-light-active-color": "#FFD600",
            "modes": {
                "light": {"app-theme-color": "#F2F2F7", "card-background-color": "#FFFFFF"},
                "dark": {"app-theme-color": "#000000", "card-background-color": "#1C1C1E"},
            },
        }
    }


def _with(mutator: Any) -> dict[str, Any]:
    themes = copy.deepcopy(_valid())
    mutator(themes["Test Theme"])
    return themes


def test_valid_theme_returns_names() -> None:
    assert validate_themes(_valid(), 100) == ("Test Theme",)


def test_valid_complete_primary_scale_is_allowed() -> None:
    themes = _with(lambda t: t.update(dict.fromkeys(PRIMARY_STEPS, "#000000")))
    assert validate_themes(themes, 100) == ("Test Theme",)


@pytest.mark.parametrize(
    ("rule", "document", "size"),
    [
        ("PF-001", _valid(), 256 * 1024 + 1),
        ("TH-001", [], 10),
        ("TH-001", {}, 10),
        ("TH-001", {"Name": "text"}, 10),
        ("TH-019", {1: {}}, 10),
        ("TH-019", {"x" * 33: {}}, 10),
        ("TH-019", {"Théme": {}}, 10),
        ("TH-004", {"Name": {"primary-color": "#000000"}}, 10),
        ("TH-004", {"Name": {"modes": {"light": {}}}}, 10),
        ("TH-002", _with(lambda t: t.update({"--primary-color": "#000000"})), 10),
        ("TH-002", _with(lambda t: t.update({"Primary-Color": "#000000"})), 10),
        ("TH-003", _with(lambda t: t.update({"primary-color": 5})), 10),
        ("TH-006", _with(lambda t: t["modes"]["light"].update({"extra-color": "#000000"})), 10),
        ("TH-012", _with(lambda t: [t["modes"][m].pop("app-theme-color") for m in ("light", "dark")]), 10),
        ("TH-007", _with(lambda t: t.update({"ha-color-primary-50": "#3C8CFF"})), 10),
        ("TH-010", _with(lambda t: t.update({"mdc-typography-body1-font-size": "1px"})), 10),
        ("TH-010", _with(lambda t: t.update({"switch-checked-color": "#000000"})), 10),
        ("TH-010", _with(lambda t: t.update({"md-filled-chip-container-color": "#000000"})), 10),
        ("TH-011", _with(lambda t: t.update({"state-a-b-c-d-color": "#000000"})), 10),
        ("TH-011", _with(lambda t: t.update({"state--color": "#000000"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "@import 'x'"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "red; color: blue"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "expression(1)"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "javascript:alert(1)"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "a\nb"})), 10),
        ("PF-009", _with(lambda t: t.update({"a-b": "url(https://example.invalid/x.png)"})), 10),
        ("PF-009", _with(lambda t: t.update({"a-b": "url(data:image/png,AAAA)"})), 10),
        ("PF-009", _with(lambda t: t.update({"a-b": "url(data:image/svg+xml," + "A" * 17000 + ")"})), 10),
        ("PF-009", _with(lambda t: t.update({"a-b": "url(unterminated"})), 10),
        (
            "PF-009",
            _with(lambda t: t.update({"a-b": 'url("data:image/svg+xml,%3Csvg%3E") url(https://evil.invalid/x'})),
            10,
        ),
        ("SEC-009", _with(lambda t: t.update({"a-b": "\\75rl(https://evil.invalid/x.png)"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": '-webkit-image-set("https://evil.invalid/x.png" 1x)'})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": 'image-set("x.png" 1x)'})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": 'src("//evil.invalid/x.png")'})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "red\x0cblue"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "<script>alert(1)</script>"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": "/*url(data:image/svg+xml,*/image-set(var(--x)1x)"})), 10),
        ("SEC-009", _with(lambda t: t.update({"a-b": '"https:/evil.invalid/x.png"'})), 10),
        ("TH-003", _with(lambda t: t.update({"a-b": "\ud800"})), 10),
        ("TH-004", _with(lambda t: t["modes"].update({"evil": {"a-b": "x"}})), 10),
        ("PF-001", _with(lambda t: t.update({f"k{i}": "x" * 50 for i in range(1500)})), 10),
    ],
)
def test_broken_fixture_names_its_rule(rule: str, document: Any, size: int) -> None:
    with pytest.raises(ThemeValidationError) as err:
        validate_themes(document, size)
    assert err.value.rule_id == rule
    assert rule in str(err.value)


def test_percent_encoded_svg_data_url_is_allowed() -> None:
    themes = _with(lambda t: t.update({"a-b": 'url("data:image/svg+xml,%3Csvg%3E%3C/svg%3E")'}))
    assert validate_themes(themes, 10) == ("Test Theme",)


@pytest.mark.parametrize("pack_id", ["liquid_glass", "a", "pack_2"])
def test_valid_pack_ids(pack_id: str) -> None:
    validate_pack_id(pack_id)


@pytest.mark.parametrize("pack_id", ["", "../evil", "Upper", "2start", "a b", "x" * 33, "a.yaml"])
def test_invalid_pack_ids(pack_id: str) -> None:
    with pytest.raises(ThemeValidationError):
        validate_pack_id(pack_id)


@pytest.mark.parametrize("name", ["", "x" * 33, "naïve", "tab\tname"])
def test_invalid_theme_names(name: str) -> None:
    with pytest.raises(ThemeValidationError):
        validate_theme_name(name)


@pytest.mark.parametrize("name", ["default", "none", " lead", "trail ", "   "])
def test_reserved_or_padded_theme_names_are_rejected(name: str) -> None:
    with pytest.raises(ThemeValidationError) as err:
        validate_theme_name(name)
    assert err.value.rule_id == "TH-019"


def test_non_string_values_are_rejected_before_the_size_is_measured() -> None:
    themes = _with(lambda t: t.update({"primary-color": datetime.date(2024, 1, 1)}))
    with pytest.raises(ThemeValidationError) as err:
        validate_themes(themes, 10)
    assert err.value.rule_id == "TH-003"


def test_nested_value_is_rejected_without_recursing() -> None:
    nested: Any = "x"
    for _ in range(5000):
        nested = [nested]
    with pytest.raises(ThemeValidationError) as err:
        validate_themes(_with(lambda t: t.update({"a-b": nested})), 10)
    assert err.value.rule_id == "TH-003"
