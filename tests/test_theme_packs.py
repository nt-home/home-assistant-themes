"""Compatibility and accessibility checks of every packaged theme (TR-A11Y, TR-VAL-04)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from homeassistant.components.frontend.helpers import THEME_SCHEMA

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
SIDEBAR_TEXT = (
    "sidebar-text-color",
    "sidebar-icon-color",
    "sidebar-selected-text-color",
    "sidebar-selected-icon-color",
)
GLASS_TEXT = (
    ("app-header-background-color", ("app-header-text-color",)),
    ("ha-dialog-surface-background", ("primary-text-color", SECONDARY_TEXT)),
    ("ha-bottom-sheet-surface-background", ("primary-text-color", SECONDARY_TEXT)),
    ("sidebar-background-color", SIDEBAR_TEXT),
)
WORST_CASE_BACKDROPS = ("#FFFFFF", "#000000")
SPECULAR_TOP_LINE = {
    "light": "inset 0 1px 0 rgba(255, 255, 255, 0.60)",
    "dark": "inset 0 1px 0 rgba(255, 255, 255, 0.18)",
}
SCRIM_FILTER = {"light": "blur(8px) brightness(0.8)", "dark": "blur(8px) brightness(0.55)"}
SCRIM_KEYS = ("ha-dialog-scrim-backdrop-filter", "dialog-backdrop-filter", "ha-bottom-sheet-scrim-backdrop-filter")
# AD-007, AD-010 (light value per D-D04), AD-012 and AD-053 values per mode, and the AD-019 font stacks.
APPLE_FOUNDATIONS = {
    "light": {
        "primary-color": "#1A60DD",
        SECONDARY_TEXT: "#636366",
        "ha-checkbox-border-color": "#86868B",
        "ha-switch-border-color": "#86868B",
        "ha-switch-checked-border-color": "#008932",
        "ha-switch-checked-background-color": "#34C759",
    },
    "dark": {
        "primary-color": "#0091FF",
        SECONDARY_TEXT: "#98989F",
        "ha-checkbox-border-color": "#8E8E93",
        "ha-switch-border-color": "#8E8E93",
        "ha-switch-checked-border-color": "#4AD968",
        "ha-switch-checked-background-color": "#30D158",
    },
}
SYSTEM_FONTS = {
    "ha-font-family-body": '-apple-system, BlinkMacSystemFont, "SF Pro", system-ui, "Segoe UI", Roboto, sans-serif',
    "ha-font-family-heading": '-apple-system, BlinkMacSystemFont, "SF Pro", system-ui, "Segoe UI", Roboto, sans-serif',
    "ha-font-family-code": 'ui-monospace, "SF Mono", Menlo, monospace',
}
# Shape and Radius table of the Apple Design instructions, and the D-D05 tile text styles (Subheadline, Footnote).
RADII = {
    "ha-card-border-radius": "20px",
    "ha-picture-border-radius": "20px",
    "ha-section-border-radius": "28px",
    "ha-dialog-border-radius": "28px",
    "ha-bottom-sheet-border-radius": "28px",
    "ha-tooltip-border-radius": "8px",
}
TILE_TEXT = {"ha-tile-info-primary-font-size": "15px", "ha-tile-info-secondary-font-size": "13px"}
BOUNDARY_SWITCH_KEYS = ("ha-switch-border-color", "ha-switch-checked-border-color", "ha-checkbox-border-color")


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


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_dialog_carries_a_specular_top_line(mode: str) -> None:
    """AD-035: dialogs add a brighter 1 px top line to the rim, the light catch of Liquid Glass."""
    assert SPECULAR_TOP_LINE[mode] in _scope(THEMES[EVERYDAY], mode)["dialog-box-shadow"]


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_scrims_blur_and_dim_per_mode(mode: str) -> None:
    """Materials table: the scrim blurs 8 px and dims to 80 percent (light) or 55 percent (dark) brightness."""
    scope = _scope(THEMES[EVERYDAY], mode)
    for key in SCRIM_KEYS:
        assert scope[key] == SCRIM_FILTER[mode], f"{mode} {key}"


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_cards_are_solid_borderless_and_shadowless(mode: str) -> None:
    """AD-031 and the Home app card pattern: cards are the content layer, solid and separated by tone."""
    theme = THEMES[EVERYDAY]
    scope = _scope(theme, mode)
    card = _resolve(theme, mode, CARD)
    assert _resolve(theme, mode, "ha-card-background") == card
    assert _resolve(theme, mode, "ha-data-table-background") == card
    assert scope["ha-card-border-width"] == "0px"
    assert scope["ha-card-box-shadow"] == "none"


@pytest.mark.parametrize("name", list(THEMES))
def test_no_glass_on_the_content_layer(name: str) -> None:
    """AD-031: no theme blurs cards."""
    for mode in ("light", "dark"):
        assert "ha-card-backdrop-filter" not in _scope(THEMES[name], mode)


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_apple_foundation_values(mode: str) -> None:
    """AD-007, AD-010, AD-012 and AD-053: accent, secondary label, control boundary and switch colours."""
    theme = THEMES[EVERYDAY]
    for key, expected in APPLE_FOUNDATIONS[mode].items():
        assert _resolve(theme, mode, key) == expected, f"{mode} {key}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_control_boundaries_meet_non_text_contrast(name: str, mode: str) -> None:
    """AD-012, AD-053: switch and checkbox boundaries reach 3:1 on cards and on the page."""
    theme = THEMES[name]
    for key in BOUNDARY_SWITCH_KEYS:
        for background in BOUNDARY_BACKGROUNDS:
            ratio = _ratio(_resolve(theme, mode, key), _resolve(theme, mode, background))
            assert ratio >= GLYPH_MINIMUM, f"{name} {mode} {key} on {background}: {ratio:.2f}"


@pytest.mark.parametrize("name", list(THEMES))
def test_system_font_stacks_and_type_scale(name: str) -> None:
    """AD-019 font stacks, and D-D05 Subheadline (15 px) and Footnote (13 px) tile text."""
    theme = THEMES[name]
    for key, expected in SYSTEM_FONTS.items():
        assert theme[key] == expected, key
    for key, size in TILE_TEXT.items():
        assert _resolve(theme, "light", key).startswith(f"calc({size} "), key


@pytest.mark.parametrize("name", list(THEMES))
def test_radii_follow_the_shape_table(name: str) -> None:
    """Shape and Radius table: card, picture, section (card + 8 px padding), dialog, sheet and tooltip."""
    for key, expected in RADII.items():
        assert _resolve(THEMES[name], "light", key) == expected, key


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_sidebar_text_meets_aa_on_worst_case_backdrops(name: str, mode: str) -> None:
    """AD-033, AD-065, D-D01: sidebar labels and the accent selection keep 4.5:1 over a white or black page."""
    theme = THEMES[name]
    for backdrop in WORST_CASE_BACKDROPS:
        flat = _flatten(_resolve(theme, mode, "sidebar-background-color"), backdrop)
        for text in SIDEBAR_TEXT:
            ratio = _ratio(_resolve(theme, mode, text), flat)
            assert ratio >= TEXT_MINIMUM, f"{name} {mode} {text} over {backdrop}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_secondary_and_input_text_meet_aa_on_their_surfaces(name: str, mode: str) -> None:
    """AD-010, AD-062: secondary text on the section surface and the input label on the input fill reach 4.5:1."""
    theme = THEMES[name]
    section = _resolve(theme, mode, "secondary-background-color")
    assert _ratio(_resolve(theme, mode, SECONDARY_TEXT), section) >= TEXT_MINIMUM
    field = _flatten(_resolve(theme, mode, "input-fill-color"), _resolve(theme, mode, CARD))
    assert _ratio(_resolve(theme, mode, "input-label-ink-color"), field) >= TEXT_MINIMUM
