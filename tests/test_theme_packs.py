"""Compatibility and accessibility checks of every packaged theme (TR-A11Y, TR-VAL-04)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from homeassistant.components.frontend import THEME_SCHEMA

from custom_components.home_assistant_themes.infrastructure.catalog import PackagedThemeCatalog

PACKAGED = Path(__file__).resolve().parent.parent / "custom_components" / "home_assistant_themes" / "themes"
PACKS = PackagedThemeCatalog(PACKAGED).list_packs()
THEMES = {name: yaml.safe_load(pack.text)[name] for pack in PACKS for name in pack.theme_names}
HIGH_CONTRAST = "NTHome Liquid Glass Contrast"
TEXT_PAIRS = (
    ("primary-text-color", "card-background-color"),
    ("secondary-text-color", "card-background-color"),
    ("primary-text-color", "primary-background-color"),
    ("secondary-text-color", "primary-background-color"),
    ("primary-color", "card-background-color"),
    ("text-primary-color", "primary-color"),
    ("error-color", "card-background-color"),
    ("ha-color-text-link", "card-background-color"),
)
GLYPH_PAIRS = (("state-active-color", "card-background-color"), ("state-inactive-color", "card-background-color"))
TEXT_MINIMUM = 4.5
GLYPH_MINIMUM = 3.0
HIGH_CONTRAST_TEXT_MINIMUM = 7.0
SECONDARY_TEXT = "secondary-text-color"


def _resolve(theme: dict[str, Any], mode: str, key: str) -> str:
    scope = {**{k: v for k, v in theme.items() if k != "modes"}, **theme["modes"][mode]}
    value = scope[key]
    for _ in range(10):
        if not value.startswith("var(--"):
            return str(value)
        value = scope[value.removeprefix("var(--").removesuffix(")")]
    raise AssertionError(f"unresolved variable chain for {key}")


def _luminance(colour: str) -> float:
    channels = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _ratio(first: str, second: str) -> float:
    high, low = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("name", list(THEMES))
def test_theme_passes_home_assistant_schema(name: str) -> None:
    THEME_SCHEMA(THEMES[name])


def test_theme_names_are_unique_across_packs() -> None:
    names = [name for pack in PACKS for name in pack.theme_names]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("name", list(THEMES))
def test_defines_a_complete_primary_scale_and_both_modes(name: str) -> None:
    theme = THEMES[name]
    assert {"light", "dark"} <= set(theme["modes"])
    assert sum(key.startswith("ha-color-primary-") for key in theme) == 11


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_text_pairs_meet_wcag_aa(name: str, mode: str) -> None:
    for foreground, background in TEXT_PAIRS:
        ratio = _ratio(_resolve(THEMES[name], mode, foreground), _resolve(THEMES[name], mode, background))
        assert ratio >= TEXT_MINIMUM, f"{name} {mode} {foreground} on {background}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_state_glyph_colours_meet_non_text_contrast(name: str, mode: str) -> None:
    for foreground, background in GLYPH_PAIRS:
        ratio = _ratio(_resolve(THEMES[name], mode, foreground), _resolve(THEMES[name], mode, background))
        assert ratio >= GLYPH_MINIMUM, f"{name} {mode} {foreground}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_high_contrast_theme_text_meets_aaa(mode: str) -> None:
    theme = THEMES[HIGH_CONTRAST]
    for foreground in ("primary-text-color", SECONDARY_TEXT):
        ratio = _ratio(_resolve(theme, mode, foreground), _resolve(theme, mode, "card-background-color"))
        assert ratio >= HIGH_CONTRAST_TEXT_MINIMUM, f"{mode} {foreground}: {ratio:.2f}"
