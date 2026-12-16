"""Compatibility and accessibility checks of every packaged theme (TR-A11Y, TR-VAL-04)."""

from __future__ import annotations

import re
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
    ("ha-color-on-primary-normal", "card-background-color"),
)
GLYPH_PAIRS = (("state-active-color", "card-background-color"), ("state-inactive-color", "card-background-color"))
TEXT_MINIMUM = 4.5
GLYPH_MINIMUM = 3.0
HIGH_CONTRAST_TEXT_MINIMUM = 7.0
SECONDARY_TEXT = "secondary-text-color"
CARD = "card-background-color"
BOUNDARY_MINIMUM = 4.5
CODE_MINIMUM = 4.5
HEX_COLOUR = re.compile(r"#[0-9A-F]{6}")
RGBA_COLOUR = re.compile(r"rgba\((\d+), (\d+), (\d+), ([0-9.]+)\)")
LEGACY_PRIMARY_SHADES = ("dark-primary-color", "darker-primary-color", "light-primary-color")
CODE_TOKENS = (
    "codemirror-keyword",
    "codemirror-atom",
    "codemirror-number",
    "codemirror-def",
    "codemirror-variable",
    "codemirror-string",
    "codemirror-comment",
    "codemirror-tag",
    "codemirror-meta",
)
BOUNDARY_KEYS = (
    "ha-card-border-color",
    "divider-color",
    "outline-color",
    "entities-divider-color",
    "input-idle-line-color",
    "ha-bar-background-color",
    "ha-progress-bar-track-color",
    "scrollbar-thumb-color",
    "timeline-line-color",
    "markdown-table-border-color",
)
BOUNDARY_BACKGROUNDS = (CARD, "primary-background-color")
SOLID_SURFACE_KEYS = (
    "lovelace-background",
    "ha-panel-background",
    "ha-panel-toolbar-background",
    "ha-card-background",
    "ha-data-table-background",
    "app-header-background-color",
    "ha-dialog-surface-background",
    "ha-bottom-sheet-surface-background",
    "ha-tooltip-background-color",
)


def _scope(theme: dict[str, Any], mode: str) -> dict[str, str]:
    return {**{k: v for k, v in theme.items() if k != "modes"}, **theme["modes"][mode]}


def _resolve(theme: dict[str, Any], mode: str, key: str) -> str:
    scope = _scope(theme, mode)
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


def _flatten(colour: str, backdrop: str) -> str:
    """Composite an rgba() colour over an opaque hex backdrop and return the hex result."""
    match = RGBA_COLOUR.fullmatch(colour)
    if match is None:
        return colour
    alpha = float(match.group(4))
    channels = [int(match.group(i)) * alpha + int(backdrop[2 * i - 1 : 2 * i + 1], 16) * (1 - alpha) for i in (1, 2, 3)]
    return "#" + "".join(f"{round(c):02X}" for c in channels)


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


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_legacy_primary_shades_follow_the_primary_scale(name: str, mode: str) -> None:
    # The frontend skips generating these when any ha-color-primary-* key exists, so they would stay stock blue.
    theme = THEMES[name]
    scale = {v for k, v in theme.items() if k.startswith("ha-color-primary-")}
    for key in LEGACY_PRIMARY_SHADES:
        assert _resolve(theme, mode, key) in scale, f"{name} {mode} {key}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_code_editor_tokens_meet_aa_on_the_code_background(name: str, mode: str) -> None:
    theme = THEMES[name]
    background = _flatten(_resolve(theme, mode, "code-editor-background-color"), _resolve(theme, mode, CARD))
    for key in CODE_TOKENS:
        ratio = _ratio(_resolve(theme, mode, key), background)
        assert ratio >= CODE_MINIMUM, f"{name} {mode} {key}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_every_system_colour_and_role_meets_non_text_contrast_on_cards(name: str, mode: str) -> None:
    scope = _scope(THEMES[name], mode)
    keys = [k for k, v in scope.items() if k.startswith("nth-") or v.startswith("var(--nth-")]
    assert keys
    card = _resolve(THEMES[name], mode, CARD)
    for key in keys:
        ratio = _ratio(_resolve(THEMES[name], mode, key), card)
        assert ratio >= GLYPH_MINIMUM, f"{name} {mode} {key}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_high_contrast_boundaries_are_one_opaque_colour_reaching_aa(mode: str) -> None:
    theme = THEMES[HIGH_CONTRAST]
    colours = {_resolve(theme, mode, key) for key in BOUNDARY_KEYS}
    assert len(colours) == 1
    (boundary,) = colours
    assert HEX_COLOUR.fullmatch(boundary), f"{mode} boundary is not an opaque hex colour: {boundary}"
    for background in BOUNDARY_BACKGROUNDS:
        ratio = _ratio(boundary, _resolve(theme, mode, background))
        assert ratio >= BOUNDARY_MINIMUM, f"{mode} boundary on {background}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_high_contrast_theme_uses_solid_surfaces_without_blur(mode: str) -> None:
    theme = THEMES[HIGH_CONTRAST]
    scope = _scope(theme, mode)
    assert not [k for k in scope if "backdrop-filter" in k]
    assert not [k for k, v in scope.items() if "blur(" in v]
    for key in SOLID_SURFACE_KEYS:
        value = _resolve(theme, mode, key)
        assert HEX_COLOUR.fullmatch(value), f"{mode} {key} is not a solid colour: {value}"


EVERYDAY = "NTHome Liquid Glass"
MAX_BLUR_PX = 24
BLUR_VALUE = re.compile(r"blur\((\d+)px\)")
HEADER_EDGE = {"light": "1px solid rgba(255, 255, 255, 0.40)", "dark": "1px solid rgba(255, 255, 255, 0.12)"}
DIALOG_RIM = {"light": "inset 0 0 0 1px rgba(255, 255, 255, 0.40)", "dark": "inset 0 0 0 1px rgba(255, 255, 255, 0.12)"}
GLASS_TEXT = (
    ("app-header-background-color", ("app-header-text-color",)),
    ("ha-dialog-surface-background", ("primary-text-color", SECONDARY_TEXT)),
    ("ha-bottom-sheet-surface-background", ("primary-text-color", SECONDARY_TEXT)),
)
WORST_CASE_BACKDROPS = ("#FFFFFF", "#000000")


@pytest.mark.parametrize("name", [n for n in THEMES if n != HIGH_CONTRAST])
def test_blur_never_exceeds_the_limit(name: str) -> None:
    """AD-032: every blur radius is at most 24 px."""
    scope = _scope(THEMES[name], "light")
    radii = [int(m) for k, v in scope.items() if "filter" in k for m in BLUR_VALUE.findall(v)]
    assert radii
    assert max(radii) <= MAX_BLUR_PX


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_glass_surfaces_carry_a_highlight_edge(mode: str) -> None:
    """AD-035: the header edge and the dialog rim are 1 px highlights at 40 percent (light) or 12 percent (dark)."""
    scope = _scope(THEMES[EVERYDAY], mode)
    assert scope["app-header-border-bottom"] == HEADER_EDGE[mode]
    assert DIALOG_RIM[mode] in scope["dialog-box-shadow"]


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_glass_text_meets_aa_on_worst_case_backdrops(mode: str) -> None:
    """AD-033: text on a translucent surface keeps 4.5:1 over a white page and a black page."""
    theme = THEMES[EVERYDAY]
    for surface, texts in GLASS_TEXT:
        for backdrop in WORST_CASE_BACKDROPS:
            flat = _flatten(_resolve(theme, mode, surface), backdrop)
            for text in texts:
                ratio = _ratio(_resolve(theme, mode, text), flat)
                assert ratio >= TEXT_MINIMUM, f"{mode} {text} on {surface} over {backdrop}: {ratio:.2f}"
