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
SCRIPTS = PACKAGED.parent / "frontend"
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


# Palette steps the frontend (20261125.7, semantic.globals.ts) uses when a theme does not set the token itself.
PALETTES = {"primary": "primary", "neutral": "neutral", "danger": "red", "warning": "orange", "success": "green"}
STOCK_FILL_STEPS = {
    "light": {"quiet": ("95", "90"), "normal": ("90", "80"), "loud": ("40", "30")},
    "dark": {"quiet": ("05", "10"), "normal": ("10", "20"), "loud": ("40", "30")},
}
STOCK_LOUD_EXCEPTIONS = {
    ("light", "danger"): ("50", "40"),
    ("light", "success"): ("50", "40"),
    ("light", "warning"): ("70", "50"),
    ("dark", "neutral"): ("60", "70"),
}
STOCK_ON_STEPS = {"light": {"quiet": "50", "normal": "40"}, "dark": {"quiet": "70", "normal": "60"}}
LAST_CHART_COLOUR = 54
MUSHROOM_REFERENCE = re.compile(r"var\(--rgb-(nth-[a-z]+)\)")
# The label of a text area covers the scrolling text below it, so a translucent field fill would mix both texts.
FORM_BACKGROUNDS = ("ha-color-form-background", "ha-color-form-background-hover", "ha-color-form-background-disabled")
SHARED_ROLES = {
    "ha-color-text-primary": "primary-text-color",
    "ha-color-text-secondary": SECONDARY_TEXT,
    "ha-color-on-surface-default": "primary-text-color",
    "ha-color-surface-default": CARD,
    "ha-color-surface-low": "primary-background-color",
    "clear-background-color": CARD,
}
STOCK_FALLBACK_KEYS = (
    "app-header-edit-background-color",
    "app-header-edit-text-color",
    "ha-label-badge-label-color",
    "input-hover-line-color",
    "input-outlined-idle-border-color",
    "input-dropdown-icon-color",
    "outline-hover-color",
    "codemirror-operator",
    "codemirror-property",
    "codemirror-qualifier",
    "codemirror-string2",
    "codemirror-variable-2",
)


def _token(theme: dict[str, Any], mode: str, key: str, palette: str, step: str) -> str:
    """Resolve a semantic token as the frontend does: the theme value first, else the stock palette step."""
    return _resolve(theme, mode, key if key in _scope(theme, mode) else f"ha-color-{palette}-{step}")


@pytest.mark.parametrize("level", ["quiet", "normal", "loud"])
@pytest.mark.parametrize("role", list(PALETTES))
@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_button_labels_meet_aa_at_rest_and_on_hover(name: str, mode: str, role: str, level: str) -> None:
    """D-D06: the text of every button, tab and chip variant reaches 4.5:1 on its own fill."""
    theme = THEMES[name]
    steps = STOCK_FILL_STEPS[mode][level]
    if level == "loud":
        steps = STOCK_LOUD_EXCEPTIONS.get((mode, role), steps)
        label = "#FFFFFF"
        assert f"ha-color-on-{role}-loud" not in _scope(theme, mode), "toasts need the stock white loud label"
    else:
        step = STOCK_ON_STEPS[mode][level]
        label = _token(theme, mode, f"ha-color-on-{role}-{level}", PALETTES[role], step)
    for state, step in zip(("resting", "hover"), steps, strict=True):
        fill = _token(theme, mode, f"ha-color-fill-{role}-{level}-{state}", PALETTES[role], step)
        ratio = _ratio(label, fill)
        assert ratio >= TEXT_MINIMUM, f"{name} {mode} {role} {level} {state}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_code_stays_readable_on_the_marked_lines_of_framed_editors(name: str, mode: str) -> None:
    """app-theme.js marks the active line and the selection of a code editor with these two fills."""
    theme = THEMES[name]
    line = _token(theme, mode, "ha-color-fill-neutral-normal-resting", "neutral", STOCK_FILL_STEPS[mode]["normal"][0])
    selection = _token(
        theme, mode, "ha-color-fill-primary-normal-hover", "primary", STOCK_FILL_STEPS[mode]["normal"][1]
    )
    for background, minimum in ((line, CODE_MINIMUM), (selection, GLYPH_MINIMUM)):
        for key in CODE_TOKENS:
            ratio = _ratio(_resolve(theme, mode, key), background)
            assert ratio >= minimum, f"{name} {mode} {key} on {background}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_form_fields_are_opaque_and_their_text_and_placeholder_meet_aa(name: str, mode: str) -> None:
    """AD-062: value, label and placeholder (the frontend reads ha-color-neutral-60) reach 4.5:1 on the field."""
    theme = THEMES[name]
    for key in FORM_BACKGROUNDS:
        assert HEX_COLOUR.fullmatch(_resolve(theme, mode, key)), f"{name} {mode} {key} is not opaque"
    for text in ("primary-text-color", SECONDARY_TEXT, "ha-color-neutral-60"):
        ratio = _ratio(_resolve(theme, mode, text), _resolve(theme, mode, FORM_BACKGROUNDS[0]))
        assert ratio >= TEXT_MINIMUM, f"{name} {mode} {text}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_semantic_tokens_match_the_classic_variables(name: str, mode: str) -> None:
    """TH-015: new and older components show one value per role."""
    for token, classic in SHARED_ROLES.items():
        assert _resolve(THEMES[name], mode, token) == _resolve(THEMES[name], mode, classic), token


@pytest.mark.parametrize("name", list(THEMES))
def test_no_component_falls_back_to_a_stock_colour(name: str) -> None:
    """S03, S06, S10: names the frontend reads with a fixed fallback colour are set in both modes."""
    for mode in ("light", "dark"):
        for key in STOCK_FALLBACK_KEYS:
            assert _resolve(THEMES[name], mode, key).startswith(("#", "rgba(")), f"{mode} {key}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_all_chart_colours_are_themed_distinct_and_visible(name: str, mode: str) -> None:
    """S11: the 54 series colours are unique and reach 3:1 on cards."""
    theme = THEMES[name]
    colours = [_resolve(theme, mode, f"color-{index}") for index in range(1, LAST_CHART_COLOUR + 1)]
    assert len(set(colours)) == LAST_CHART_COLOUR
    for index, colour in enumerate(colours, start=1):
        assert _ratio(colour, _resolve(theme, mode, CARD)) >= GLYPH_MINIMUM, f"{name} {mode} color-{index}"


@pytest.mark.parametrize("name", list(THEMES))
def test_mushroom_colours_point_to_generated_triplets(name: str) -> None:
    """Home Assistant derives rgb-nth-* only from hex values, so every referenced colour is hex in both modes."""
    theme = THEMES[name]
    references = {k: v for k, v in theme.items() if k.startswith("mush-rgb-")}
    assert references
    for key, value in references.items():
        match = MUSHROOM_REFERENCE.fullmatch(value)
        assert match, f"{key}: {value}"
        for mode in ("light", "dark"):
            assert HEX_COLOUR.fullmatch(theme["modes"][mode][match.group(1)]), f"{mode} {key}"


@pytest.mark.parametrize("name", list(THEMES))
def test_sidebar_rows_keep_the_width_of_the_fixed_sidebar(name: str) -> None:
    """D-D06: the frontend fixes the sidebar at 256 px, so wider rows would cut off the count badges."""
    assert not {"ha-sidebar-expanded-width", "ha-sidebar-expanded-item-width"} & THEMES[name].keys()


HISTORY_KEYS = ("history-unknown-color", "history-unavailable-color")
BAR_PAIRS = (
    ("primary-color", "ha-bar-background-color"),
    ("ha-progress-bar-indicator-color", "ha-progress-bar-track-color"),
)
# The frontend writes black on a timeline bar above this luminance and white below it.
TIMELINE_LABEL_THRESHOLD = 0.5


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
@pytest.mark.parametrize("key", HISTORY_KEYS)
def test_timeline_labels_are_readable_when_a_state_is_missing(name: str, mode: str, key: str) -> None:
    """Regression: the unavailable label was white on a transparent bar, so invisible on a light card."""
    colour = _resolve(THEMES[name], mode, key)
    assert HEX_COLOUR.fullmatch(colour), f"{name} {mode} {key} is not opaque: {colour}"
    label = "#000000" if _luminance(colour) > TIMELINE_LABEL_THRESHOLD else "#FFFFFF"
    assert _ratio(label, colour) >= TEXT_MINIMUM


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_unknown_periods_are_visible_on_cards(name: str, mode: str) -> None:
    theme = THEMES[name]
    assert _ratio(_resolve(theme, mode, "history-unknown-color"), _resolve(theme, mode, CARD)) >= GLYPH_MINIMUM


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_bar_fill_stands_out_from_its_track(name: str, mode: str) -> None:
    """Regression: the bars of the Contrast theme reached 1.02:1 between the filled and the empty part."""
    theme = THEMES[name]
    card = _resolve(theme, mode, CARD)
    for fill, track in BAR_PAIRS:
        ratio = _ratio(_resolve(theme, mode, fill), _flatten(_resolve(theme, mode, track), card))
        assert ratio >= GLYPH_MINIMUM, f"{name} {mode} {fill} on {track}: {ratio:.2f}"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_code_editor_popups_are_opaque(name: str, mode: str) -> None:
    """The editor's popups and full screen use the editor background, so an alpha shows the code behind them."""
    assert HEX_COLOUR.fullmatch(_resolve(THEMES[name], mode, "code-editor-background-color"))


@pytest.mark.parametrize("name", list(THEMES))
def test_names_home_assistant_reads_but_never_defines_use_the_theme(name: str) -> None:
    scope = _scope(THEMES[name], "light")
    assert scope["ha-font-body"] == "var(--ha-font-family-body)"
    for key in ("ha-font-body-l", "ha-font-body-s"):
        assert scope[key].endswith("var(--ha-font-family-body)")
    assert scope["ha-color-on-error-normal"] == "var(--ha-color-on-danger-normal)"
    assert scope["ha-color-border-danger-normal"] == "var(--error-color)"


MENU_HIGHLIGHTS = ("ha-color-fill-neutral-quiet-hover", "ha-color-fill-neutral-normal-resting")
ROW_HIGHLIGHTS = (*MENU_HIGHLIGHTS, "ha-color-fill-neutral-normal-hover")
STRIPE = "table-row-alternative-background-color"
LIST_GLYPHS = ("label-badge-grey", "ha-help-tooltip-color", "ha-color-fill-neutral-loud-resting")


@pytest.mark.parametrize("name", list(THEMES))
def test_menu_and_row_highlights_are_visible_in_dark_mode(name: str) -> None:
    """Regression: the highlight of menu items and list rows had the colour of the menu itself."""
    theme = THEMES[name]
    fills = [_resolve(theme, "dark", key) for key in ROW_HIGHLIGHTS]
    assert _resolve(theme, "dark", CARD) not in fills
    for fill in fills:
        assert _ratio(_resolve(theme, "dark", SECONDARY_TEXT), fill) >= TEXT_MINIMUM
        assert _ratio(_resolve(theme, "dark", "primary-text-color"), fill) >= TEXT_MINIMUM


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_links_stay_readable_on_striped_rows(name: str, mode: str) -> None:
    theme = THEMES[name]
    assert _resolve(theme, mode, STRIPE) != _resolve(theme, mode, "primary-background-color")
    for surface in (STRIPE, "primary-background-color"):
        assert _ratio(_resolve(theme, mode, "primary-color"), _resolve(theme, mode, surface)) >= TEXT_MINIMUM


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_list_page_outlines_and_icons_meet_non_text_contrast(name: str, mode: str) -> None:
    theme = THEMES[name]
    outline = _resolve(theme, mode, "ha-assist-chip-outline-color")
    for surface in (CARD, "primary-background-color"):
        assert _ratio(outline, _resolve(theme, mode, surface)) >= GLYPH_MINIMUM
    for key in LIST_GLYPHS:
        assert _ratio(_resolve(theme, mode, key), _resolve(theme, mode, CARD)) >= GLYPH_MINIMUM, key


@pytest.mark.parametrize("name", list(THEMES))
def test_every_script_token_is_declared_in_the_theme(name: str) -> None:
    """Design values live in the theme file: a script may only read a --themes-* token that every theme declares."""
    scripts = "".join(path.read_text(encoding="utf-8") for path in sorted(SCRIPTS.glob("[!.]*.js")))
    read = set(re.findall(r"--(themes-[a-z]+(?:-[a-z]+)+)", scripts))
    assert read
    assert read == {key for key in _scope(THEMES[name], "light") if key.startswith("themes-")}


# Fonts that a script only looks for in what Home Assistant draws; it never sets them.
SEARCHED_FONTS = ('"Roboto, Noto, sans-serif"', '"12px sans-serif"', '"sans-serif"')
VISUAL_LITERAL = re.compile(
    r"#[0-9a-f]{3,8}\b(?=[;,)\s])"  # hex colours
    r"|\b(?:rgb|hsl|hwb|lab|lch|oklab|oklch)a?\("  # colour functions
    r"|\b(?!0px)\d*\.?\d+(?:px|rem|em|pt|vh|vw)\b"  # lengths; 0px switches a part off
    r"|(?::|var\([^()]*,)\s*(?:white|black|whitesmoke|gr[ae]y|red|blue|green|orange|yellow)\b"  # named colours
    r"|\b(?:serif|monospace|system-ui|Roboto|Arial)\b|\b(?:upper|lower)case\b"  # fonts and letter case
    r"|font-weight:\s*\d|font-size:\s*\d|opacity:\s*0?\.\d",
    re.IGNORECASE,
)


def _script_code(path: Path) -> str:
    """Return a script without its comments and the fonts that it only searches for."""
    code = re.sub(r"/\*.*?\*/|(?<![:\"'])//[^\n]*", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    for font in SEARCHED_FONTS:
        code = code.replace(font, "")
    return code


@pytest.mark.parametrize("path", sorted(SCRIPTS.glob("[!.]*.js")), ids=lambda path: path.name)
def test_no_script_carries_a_visual_value_of_its_own(path: Path) -> None:
    """D20: colours, sizes, fonts and shapes come from the theme file or from Home Assistant, never from a script."""
    assert VISUAL_LITERAL.findall(_script_code(path)) == []


@pytest.mark.parametrize(
    "literal", ["color: #0000006b;", "1px solid", "0.875rem", "rgba(0, 0, 0)", "var(--x, whitesmoke)", "uppercase)"]
)
def test_the_check_for_visual_values_finds_them(literal: str) -> None:
    assert VISUAL_LITERAL.search(literal)


@pytest.mark.parametrize("name", list(THEMES))
def test_field_outline_widths_come_from_the_theme(name: str) -> None:
    """The outline of a field is one step thicker while it has the focus or an error."""
    assert THEMES[name]["themes-field-border-width"] == "var(--ha-border-width-sm)"
    assert THEMES[name]["themes-field-focus-width"] == "var(--ha-border-width-md)"


@pytest.mark.parametrize("name", list(THEMES))
def test_text_sizes_of_framed_apps_follow_the_type_scale(name: str) -> None:
    """Timestamps use Caption 1 and nothing is below 11 px (AD-020); code uses the body size of the theme."""
    assert THEMES[name]["themes-app-caption-size"] == "calc(12px * var(--ha-font-size-scale))"
    assert THEMES[name]["themes-app-code-size"] == "var(--ha-font-size-m)"


@pytest.mark.parametrize("name", list(THEMES))
def test_table_rows_use_the_body_text_size(name: str) -> None:
    """Regression: table rows were set to the Footnote size, so they looked smaller than the lists on other pages."""
    scope = _scope(THEMES[name], "light")
    assert scope["themes-table-font-size"] == "var(--ha-font-size-m)"
    assert scope["ha-chip-label-size"] == "var(--ha-font-size-s)"
    assert scope["themes-table-letter-spacing"] == "normal"
    assert scope["themes-table-row-height"] == (
        "calc(2 * var(--ha-font-size-m) * var(--ha-line-height-normal)"
        " + 2 * var(--ha-space-3) + var(--ha-border-width-sm))"
    )
    assert scope["code-font-family"] == "var(--ha-font-family-code)"


FIELD_OUTLINES = ("themes-field-border-color", "themes-field-focus-color", "themes-field-invalid-color")
TOAST_BACKGROUND = "ha-color-neutral-10"
AA_ON_TOAST = ((TOAST_BACKGROUND, "rest"), ("themes-toast-action-hover-color", "hover"))


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_field_outlines_meet_non_text_contrast(name: str, mode: str) -> None:
    """D-D11, D-D16: focus and error reach 3:1 on cards and on the field, at rest only in the Contrast theme."""
    theme = THEMES[name]
    for key in FIELD_OUTLINES if name == HIGH_CONTRAST else FIELD_OUTLINES[1:]:
        for surface in (CARD, FORM_BACKGROUNDS[0]):
            ratio = _ratio(_resolve(theme, mode, key), _resolve(theme, mode, surface))
            assert ratio >= GLYPH_MINIMUM, f"{name} {mode} {key} on {surface}: {ratio:.2f}"


@pytest.mark.parametrize("name", list(THEMES))
def test_fields_follow_the_shape_table(name: str) -> None:
    """AD-062: fields have a 12 px radius and no underline, and a time field has one outline for its group."""
    assert _resolve(THEMES[name], "light", "themes-field-border-radius") == "12px"
    assert THEMES[name]["themes-field-line-opacity"] == "0"
    assert THEMES[name]["themes-field-group-line-color"] == "transparent"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_toast_actions_meet_aa(name: str, mode: str) -> None:
    """Regression: the action of a toast used the light-mode accent on the dark toast."""
    theme = THEMES[name]
    for surface, state in AA_ON_TOAST:
        ratio = _ratio(_resolve(theme, mode, "themes-toast-action-color"), _resolve(theme, mode, surface))
        assert ratio >= TEXT_MINIMUM, f"{name} {mode} {state}: {ratio:.2f}"


def _mix(colour: str, backdrop: str, share: float) -> str:
    """Return the colour mixed over the backdrop, as color-mix() and opacity do in sRGB."""
    channels = [int(colour[i : i + 2], 16) * share + int(backdrop[i : i + 2], 16) * (1 - share) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(c):02X}" for c in channels)


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_calendar_event_text_is_readable_on_every_calendar_colour(name: str, mode: str) -> None:
    """D-D12: event text reaches 4.5:1 (7:1 in the Contrast theme) on its tint, also when a past event is dimmed."""
    theme = THEMES[name]
    scope = _scope(theme, mode)
    minimum = HIGH_CONTRAST_TEXT_MINIMUM if name == HIGH_CONTRAST else TEXT_MINIMUM
    text = _resolve(theme, mode, "themes-calendar-event-color")
    tint = float(scope["themes-calendar-event-tint"].removesuffix("%")) / 100
    past = float(scope["themes-calendar-past-opacity"])
    for number in range(1, LAST_CHART_COLOUR + 1):
        fill = _mix(_resolve(theme, mode, f"color-{number}"), _resolve(theme, mode, CARD), tint)
        assert _ratio(text, fill) >= minimum, f"color-{number}"
        assert _ratio(_mix(text, fill, past), fill) >= minimum, f"past color-{number}"


@pytest.mark.parametrize("name", list(THEMES))
def test_rows_and_calendar_use_the_spacing_and_type_scale(name: str) -> None:
    """AD-022, AD-028: sizes point to the shared scale, so another theme or text size changes them too."""
    scope = _scope(THEMES[name], "light")
    assert scope["themes-row-padding-inline"] == "var(--ha-space-4)"
    assert scope["themes-calendar-day-size"] == "var(--ha-font-size-m)"
    for key in ("themes-calendar-event-size", "themes-calendar-header-size"):
        assert scope[key] == "var(--ha-font-size-s)"
    assert scope["paper-item-icon-color"] == "var(--state-icon-color)"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_tab_labels_are_readable_on_the_track_and_the_segment(name: str, mode: str) -> None:
    """AD-060, D-D13: labels reach 4.5:1 (7:1 for text at rest in the Contrast theme) on both parts."""
    theme = THEMES[name]
    text = _resolve(theme, mode, "themes-tab-active-color")
    segment = _resolve(theme, mode, "themes-tab-active-background")
    assert _ratio(text, segment) >= TEXT_MINIMUM
    backdrop = _resolve(theme, mode, "primary-background-color")
    track = _flatten(_resolve(theme, mode, "themes-tab-track-background"), backdrop)
    minimum = HIGH_CONTRAST_TEXT_MINIMUM if name == HIGH_CONTRAST else TEXT_MINIMUM
    assert _ratio(_resolve(theme, mode, "primary-text-color"), track) >= minimum
    assert segment != track


@pytest.mark.parametrize("name", list(THEMES))
def test_the_selected_tab_is_not_marked_by_colour_alone(name: str) -> None:
    theme = THEMES[name]
    assert theme["themes-tab-active-weight"] == "var(--ha-font-weight-bold)"
    assert theme["themes-tab-border-radius"] == "var(--ha-border-radius-pill)"
    ringed = "var(--nth-boundary)" in _scope(theme, "light")["themes-tab-active-shadow"]
    assert ringed is (name == HIGH_CONTRAST)


BUTTON_PAIRS = (
    ("themes-button-secondary-color", "secondary", "neutral"),
    ("themes-button-destructive-color", "destructive", "danger"),
)


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_secondary_and_destructive_buttons_are_readable(name: str, mode: str) -> None:
    """AD-057, D-D14: labels reach 4.5:1 at rest and on hover, and a destructive button is never a solid red fill."""
    theme = THEMES[name]
    for colour, kind, palette in BUTTON_PAIRS:
        for key, state in ((f"themes-button-{kind}-background", 0), (f"themes-button-{kind}-hover-background", 1)):
            token = f"ha-color-fill-{palette}-normal-{('resting', 'hover')[state]}"
            assert theme[key] == f"var(--{token})"
            fill = _token(theme, mode, token, PALETTES[palette], STOCK_FILL_STEPS[mode]["normal"][state])
            ratio = _ratio(_resolve(theme, mode, colour), fill)
            assert ratio >= TEXT_MINIMUM, f"{name} {mode} {key}: {ratio:.2f}"


@pytest.mark.parametrize("name", list(THEMES))
def test_only_the_contrast_theme_draws_a_line_around_buttons(name: str) -> None:
    expected = "var(--nth-boundary)" if name == HIGH_CONTRAST else "transparent"
    assert THEMES[name]["themes-button-secondary-border-color"] == expected


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_media_icons_and_list_follow_the_theme(name: str, mode: str) -> None:
    """D-D15: the icons of the Media page use the icon colour of every other page, and its list is a card."""
    theme = THEMES[name]
    assert theme["themes-media-icon-color"] == "var(--state-icon-color)"
    assert _ratio(_resolve(theme, mode, "themes-media-icon-color"), _resolve(theme, mode, CARD)) >= GLYPH_MINIMUM
    assert _resolve(theme, mode, "themes-media-list-background") == _resolve(theme, mode, CARD)
    assert theme["themes-media-list-border-radius"] == "var(--ha-card-border-radius)"


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_lines_of_lists_and_fields_share_the_separator_colour(name: str, mode: str) -> None:
    """D-D16: one separator colour for lists and fields; the Contrast theme keeps the control boundary."""
    theme = THEMES[name]
    assert theme["themes-list-separator-color"] == "var(--divider-color)"
    assert theme["themes-list-separator-width"] == "var(--ha-border-width-sm)"
    assert _resolve(theme, mode, "themes-field-border-color") == _resolve(theme, mode, "divider-color")
    chevron = _resolve(theme, mode, "themes-list-chevron-color")
    assert _ratio(chevron, _resolve(theme, mode, CARD)) >= GLYPH_MINIMUM


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("name", list(THEMES))
def test_the_label_identifies_a_field_with_a_light_outline(name: str, mode: str) -> None:
    """D-D16, WCAG 1.4.11: the outline may be light only because the label inside the field is readable."""
    theme = THEMES[name]
    label = _resolve(theme, mode, SECONDARY_TEXT)
    assert _ratio(label, _resolve(theme, mode, FORM_BACKGROUNDS[0])) >= TEXT_MINIMUM
