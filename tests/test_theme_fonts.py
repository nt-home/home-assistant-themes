"""Behaviour of the theme font script, run in Node.js with a minimal DOM."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "home_assistant_themes"
    / "frontend"
    / "theme-fonts.js"
)
NODE = shutil.which("node")

HARNESS = """
const [script, family, method, styles, stockRules] = process.argv.slice(1);
const style = { getPropertyValue: (name) => (name === "--ha-font-family-body" ? family : "") };
const added = [];
const extended = {};
class CanvasRenderingContext2D {
  #font = "";
  get font() { return this.#font; }
  set font(value) { this.#font = value; }
}
class CSSStyleSheet {
  cssRules = [];
  replaceSync(text) { this.text = text; }
  insertRule(rule, index) { this.cssRules.splice(index, 0, rule); }
}
class Panel { appendChild(node) { return node; } }
class Rule {
  constructor(selectorText, values) {
    this.selectorText = selectorText;
    this.values = { ...values };
    this.style = {
      getPropertyValue: (name) => this.values[name] ?? "",
      setProperty: (name, value) => { this.values[name] = value; },
    };
  }
}
// Rules that Home Assistant 2026.12 ships, and that the script joins with the tokens of the theme.
const STOCK_RULES = styles === "renamed" ? {} : JSON.parse(stockRules);
// A component as Lit builds it: the last style holds the sheet that every instance shares.
const built = {};
const component = (name) => built[name] ??= build(name);
const build = (name) => {
  if (styles === "plain") return class { static elementStyles = stylesOf[name] = ["base"]; };
  const own = new CSSStyleSheet();
  own.cssRules = Object.entries(STOCK_RULES[name] ?? {}).map(([selector, values]) => new Rule(selector, values));
  extended[name] = own.cssRules;
  return class { static elementStyles = ["base", { styleSheet: own }]; };
};
const stylesOf = {};
const DEFINED = {
  ...(styles === "none" ? { "ha-data-table": () => class {} } : {}),
  "ha-chart-base": () => Chart, "ha-panel-custom": () => Panel,
};
class Chart {}
Chart.prototype[method] = function (received) {
  return {
    color: "kept", own: received === style, textStyle: { color: "red", fontFamily: "Roboto, Noto, sans-serif" },
  };
};
Object.assign(globalThis, {
  CanvasRenderingContext2D,
  CSSStyleSheet,
  window: styles === "no-queries" ? {} : { CSSContainerRule: class {} },
  getComputedStyle: () => style,
  HTMLElement: class {},
  MutationObserver: class { observe() {} },
  customElements: { whenDefined: async (name) => (DEFINED[name] ?? (() => component(name)))() },
  document: { documentElement: {}, createElement: () => ({}), head: { appendChild: (node) => added.push(node) } },
});
(0, eval)(require("node:fs").readFileSync(script, "utf8"));
const draw = (font) => Object.assign(new CanvasRenderingContext2D(), { font }).font;
setTimeout(() => console.log(JSON.stringify({
  css: added.map((node) => node.textContent.replace(/\\s+/g, " ")),
  measured: draw("12px Roboto, Noto, sans-serif"),
  label: draw("12px sans-serif"),
  foreign: [draw("14px Arial"), draw("bold 20px sans-serif")],
  chart: new Chart()[method](style),
  plain: Object.fromEntries(Object.entries(stylesOf).map(([k, v]) => [k, v.map((sheet) => sheet.text ?? sheet)])),
  extended: Object.fromEntries(Object.entries(extended).map(([k, v]) => [
    k, v.filter((rule) => typeof rule === "string").join(" ").replace(/\\s+/g, " "),
  ])),
  joined: Object.fromEntries(Object.entries(extended).map(([k, v]) => [
    k, Object.fromEntries(v.filter((rule) => rule instanceof Rule).map((rule) => [rule.selectorText, rule.values])),
  ])),
})));
"""


ROW_TEXT = {"font-size": "0.875rem", "letter-spacing": "0.0178571em"}
ROW_HEIGHT = "var(--data-table-row-height,52px)"
CALENDAR_HEADER = "linear-gradient(red, red) var(--fc-classic-background)"
STOCK_RULES: dict[str, dict[str, dict[str, str]]] = {
    "ha-data-table": {
        ".mdc-data-table__content": ROW_TEXT,
        ".other, .mdc-data-table__cell": ROW_TEXT,
        ".mdc-data-table__header-cell": {"letter-spacing": "0.00714286em"},
        ".mdc-data-table__row": {"height": ROW_HEIGHT, "display": "flex"},
        ".group-header": {"height": ROW_HEIGHT},
        "lit-virtualizer.grouped": {"scroll-padding-top": ROW_HEIGHT},
    },
    "notification-item-template": {"ha-card .header": {"font-size": "var(--ha-font-size-2xl)", "font-weight": "400"}},
    "bluetooth-config-dashboard": {".network-card .card-header": {"padding-bottom": "var(--ha-space-2)"}},
    "ha-config-device-page": {".card-header": {"padding-bottom": "var(--ha-space-3)"}},
    "ha-icon-button-group": {":host": {"background-color": "#8b91971a"}},
    "ha-media-player-browse": {
        ".child .icon": {"color": "rgb(0, 169, 247)"},
        "ha-card .image": {"border-radius": "var(--ha-border-radius-sm)"},
        ".header-content .img": {"border-radius": "2px"},
    },
    "ha-toast": {".toast": {"border-radius": "var(--ha-border-radius-sm)"}},
    "ha-panel-calendar": {
        "ha-full-calendar": {"--calendar-border-radius": "0", "--calendar-border-width": "1px 0"},
    },
    "ha-full-calendar": {
        ".ha-fc-table-header": {"background": CALENDAR_HEADER},
        ".ha-fc-day-header-inner": {"text-transform": "uppercase"},
    },
}


def run(family: str, method: str = "_createTheme", styles: str = "list") -> dict[str, object]:
    """Run the script with a theme font and return what the page, the canvas and the chart use."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", HARNESS, str(SCRIPT), family, method, styles, json.dumps(STOCK_RULES)],
        capture_output=True,
        check=True,
        text=True,
        timeout=30,
    )
    parsed: dict[str, object] = json.loads(result.stdout)
    return parsed


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_page_and_charts_use_the_theme_font() -> None:
    """Regression: dialog titles, large values and chart text stayed in Roboto under every theme."""
    result = run('system-ui, "Segoe UI"')
    for name in ("plain", "extended", "joined"):
        result.pop(name)
    assert result == {
        "css": [
            "body { font-family: var(--ha-font-family-body); font-size: var(--ha-font-size-m); }",
        ],
        "measured": '12px system-ui, "Segoe UI"',
        "label": '12px system-ui, "Segoe UI"',
        "foreign": ["14px Arial", "bold 20px sans-serif"],
        "chart": {"color": "kept", "textStyle": {"color": "red", "fontFamily": 'system-ui, "Segoe UI"'}, "own": True},
    }


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_theme_without_a_font_keeps_the_stock_font() -> None:
    result = run("")
    assert result["measured"] == "12px Roboto, Noto, sans-serif"
    assert result["label"] == "12px sans-serif"
    assert result["chart"] == {
        "color": "kept",
        "textStyle": {"color": "red", "fontFamily": "Roboto, Noto, sans-serif"},
        "own": True,
    }


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_renamed_chart_method_leaves_the_chart_untouched() -> None:
    """A Home Assistant update that renames the private method must not break its charts."""
    chart = run("system-ui", method="_renamed")["chart"]
    assert isinstance(chart, dict)
    assert chart["textStyle"] == {"color": "red", "fontFamily": "Roboto, Noto, sans-serif"}


def joined(tag: str, styles: str = "list") -> dict[str, dict[str, str]]:
    """Return the rules of a component after the script has joined them with the tokens of the theme."""
    components = run("system-ui", styles=styles)["joined"]
    assert isinstance(components, dict)
    rules: dict[str, dict[str, str]] = components[tag]
    return rules


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_table_rows_take_size_and_spacing_from_the_theme() -> None:
    """Regression: rows ignored the text size of the theme. The fallback is the value of Home Assistant itself."""
    table = joined("ha-data-table")
    for selector in (".mdc-data-table__content", ".other, .mdc-data-table__cell"):
        assert table[selector] == {
            "font-size": "var(--themes-table-font-size, calc(var(--ha-font-size-m) * 0.875))",
            "letter-spacing": "var(--themes-table-letter-spacing, 0.0178571em)",
        }
    assert table[".mdc-data-table__header-cell"] == {
        "letter-spacing": "var(--themes-table-letter-spacing, 0.00714286em)"
    }


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_table_rows_are_at_least_as_high_as_the_theme_asks() -> None:
    """Regression: rows kept heights of 44 to 60 px. A page that needs more keeps its own height."""
    table = joined("ha-data-table")
    height = f"max(var(--themes-table-row-height, 0px), {ROW_HEIGHT})"
    assert table[".mdc-data-table__row"] == {"height": height, "display": "flex"}
    assert table[".group-header"] == {"height": height}
    assert table["lit-virtualizer.grouped"] == {"scroll-padding-top": height}


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_table_without_a_style_list_stays_untouched() -> None:
    """A Home Assistant update that stores styles differently must not break its tables."""
    result = run("system-ui", styles="none")
    assert isinstance(result["joined"], dict)
    assert "ha-data-table" not in result["joined"]
    assert result["measured"] == "12px system-ui"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_renamed_rule_keeps_the_stock_look() -> None:
    """The script holds no stock value, so it must add nothing where it finds no rule to read one from."""
    result = run("system-ui", styles="renamed")
    assert isinstance(result["joined"], dict)
    assert isinstance(result["extended"], dict)
    assert not any(result["joined"].values())
    assert result["extended"]["ha-data-table"] == ""


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_component_without_a_shared_sheet_gets_its_own() -> None:
    plain = run("system-ui", styles="plain")["plain"]
    assert isinstance(plain, dict)
    base, added = plain["notification-drawer"]
    assert base == "base"
    assert "var(--themes-notifications-background, var(--primary-background-color))" in added


EDGE = "var(--themes-field-border-width, 0px)"
FOCUS_EDGE = "var(--themes-field-focus-width, 0px)"
STOCK_RADIUS = (
    "border-radius: var(--themes-field-border-radius, var(--ha-border-radius-sm))"
    " var(--themes-field-border-radius, var(--ha-border-radius-sm))"
    " var(--themes-field-border-radius, var(--ha-border-radius-square))"
    " var(--themes-field-border-radius, var(--ha-border-radius-square));"
)


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_fields_take_their_shape_from_the_theme_and_fall_back_to_stock() -> None:
    """Regression: inputs, text areas and selects kept square lower corners and an underline under every theme."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    for tag in ("ha-input", "ha-textarea", "ha-picker-field", "ha-base-time-input"):
        assert STOCK_RADIUS in extended[tag], tag
        assert f"inset 0 0 0 {EDGE} var(--themes-field-border-color, transparent)" in extended[tag], tag
        assert f"inset 0 0 0 {FOCUS_EDGE} var(--themes-field-focus-color, transparent)" in extended[tag], tag
    for tag in ("ha-input", "ha-textarea", "ha-picker-field"):
        assert "::after { opacity: var(--themes-field-line-opacity, 1); }" in extended[tag], tag
        assert f"inset 0 0 0 {FOCUS_EDGE} var(--themes-field-invalid-color, transparent)" in extended[tag], tag


BORDERED_CHIP_FIELDS = ("ha-labels-picker", "ha-entity-type-picker", "ha-selector-select")
LINED_CHIP_FIELDS = (
    "ha-entity-name-picker",
    "ha-entity-id-format-editor",
    "ha-entity-state-content-picker",
    "ha-clock-date-format-picker",
)


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_fields_that_hold_chips_look_like_every_other_field() -> None:
    """Regression: the label picker and similar fields kept an underline, square corners and an older fill."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    for tag in (*BORDERED_CHIP_FIELDS, *LINED_CHIP_FIELDS):
        assert STOCK_RADIUS in extended[tag], tag
        assert "background-color: var(--themes-field-group-background, var(--mdc-text-field-fill-color" in extended[tag]
    for tag in BORDERED_CHIP_FIELDS:
        assert "var(--themes-field-group-line-color, var(--ha-color-border-neutral-normal))" in extended[tag], tag
        assert f"outline: {EDGE} solid var(--themes-field-border-color, transparent);" in extended[tag], tag
        assert f"outline: {FOCUS_EDGE} solid var(--themes-field-focus-color, transparent);" in extended[tag], tag
    for tag in LINED_CHIP_FIELDS:
        assert "::after { opacity: var(--themes-field-line-opacity, 1); }" in extended[tag], tag
        assert f"inset 0 0 0 {FOCUS_EDGE} var(--themes-field-focus-color, transparent)" in extended[tag], tag


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_upload_area_keeps_its_drag_colour() -> None:
    """The edge colour must not cover the accent that Home Assistant shows while a file is dragged over the area."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    assert "label.container:not(.dragged) { border-color:" in extended["ha-file-upload"]
    assert (
        "var(--themes-field-border-radius, var(--mdc-shape-small, var(--ha-border-radius-sm)))"
        in (extended["ha-file-upload"])
    )


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_added_rules_never_change_the_size_of_a_field() -> None:
    """The outline is an inset shadow, so no rule may set a width, a height, a padding or a border width."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    fields = ("ha-input", "ha-textarea", "ha-picker-field", "ha-base-time-input", "ha-file-upload")
    for tag in (*fields, *BORDERED_CHIP_FIELDS, *LINED_CHIP_FIELDS):
        for name in (" width:", "height:", "padding", "border:", "margin"):
            assert name not in extended[tag], f"{tag} {name}"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_notifications_and_calendar_fall_back_to_stock() -> None:
    """Regression: the notification drawer and the calendar page ignored the wallpaper and shape of the theme."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    assert "var(--themes-notifications-background, var(--primary-background-color))" in extended["notification-drawer"]
    assert "margin: var(--calendar-inset, 0);" in extended["ha-full-calendar"]
    assert joined("notification-item-template")["ha-card .header"] == {
        "font-size": "var(--themes-notifications-title-size, var(--ha-font-size-2xl))",
        "font-weight": "var(--themes-notifications-title-weight, 400)",
    }
    assert joined("ha-toast")[".toast"] == {
        "border-radius": "var(--themes-toast-border-radius, var(--ha-border-radius-sm))"
    }
    assert joined("ha-panel-calendar")["ha-full-calendar"] == {
        "--calendar-border-radius": "var(--themes-calendar-border-radius, 0)",
        "--calendar-border-width": "var(--themes-calendar-border-width, 1px 0)",
    }
    assert joined("ha-full-calendar") == {
        ".ha-fc-table-header": {"background": f"var(--themes-calendar-header-background, {CALENDAR_HEADER})"},
        ".ha-fc-day-header-inner": {"text-transform": "var(--themes-calendar-header-transform, uppercase)"},
    }


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_toast_action_sets_the_colour_that_the_button_reads() -> None:
    """Regression: the action stayed dark blue on the dark toast, because the button reads the library name."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    assert "--wa-color-brand-on-normal: var(--themes-toast-action-color, inherit);" in extended["ha-toast"]
    assert re.findall(r"var\\(--themes-toast-[a-z-]+\\)", extended["ha-toast"]) == []


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_clickable_rows_without_side_padding_get_the_padding_of_the_theme() -> None:
    """Regression: the text of rows such as Voice assistants touched the edge of the hover highlight."""
    rows = run("system-ui")["extended"]
    assert isinstance(rows, dict)
    assert rows["ha-list-item-base"].startswith(
        "@container style(--ha-row-item-padding-inline: 0) and style(--themes-row-padding-inline) {"
        " :host([interactive]) .base:has(.headline) { padding-inline: var(--themes-row-padding-inline); } }"
    )


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_calendar_events_use_the_theme_only_while_it_declares_them() -> None:
    """Regression: events were solid blocks with black or white text in the fixed sizes of the calendar library."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    calendar = extended["ha-full-calendar"]
    stock, _, themed = calendar.partition("@container style(--themes-calendar-event-tint) {")
    assert "var(--fc-event-color) var(--themes-calendar-event-tint), var(--fc-classic-background)" in themed
    assert "color: var(--themes-calendar-event-color);" in themed
    assert ".ha-fc-row-event:not(.tentative) { background-color:" in themed
    for name in ("event", "past", "day", "header-size", "title", "popover"):
        assert f"--themes-calendar-{name}" not in stock, name


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_browser_without_style_queries_keeps_the_stock_rows() -> None:
    """An unknown at-rule makes insertRule throw, so the script must not try it."""
    extended = run("system-ui", styles="no-queries")["extended"]
    assert isinstance(extended, dict)
    assert "ha-list-item-base" not in extended
    assert "@container" not in "".join(extended.values())


TAB_TAGS = ("ha-tab", "ha-tab-group", "ha-tab-group-tab", "hass-tabs-subpage")


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_tabs_become_a_segmented_control_only_while_the_theme_asks_for_it() -> None:
    """Regression: tabs kept the square highlight and the underline of Home Assistant under every theme."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    for tag in TAB_TAGS:
        assert extended[tag].startswith("@container style(--themes-tab-track-background) {"), tag
    for tag in ("ha-tab", "ha-tab-group-tab"):
        assert "background: var(--themes-tab-track-background);" in extended[tag], tag
        assert "background: var(--themes-tab-active-background);" in extended[tag], tag
        assert "font-weight: var(--themes-tab-active-weight);" in extended[tag], tag
    assert ":host(:not([narrow])[active]) div { border-bottom: none; }" in extended["ha-tab"]
    assert "border-block-end: none; margin-block-end: 0;" in extended["ha-tab-group"]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_track_of_tabs_takes_no_room() -> None:
    """Pages set the height and padding of their tabs, so the track and the segment only lie behind them."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    for tag in TAB_TAGS:
        for name in ("padding", "height:", " width:", "flex", "pointer-events"):
            assert name not in extended[tag], f"{tag} {name}"
    for tag in ("ha-tab", "ha-tab-group-tab"):
        assert extended[tag].count("position: absolute; z-index: -") == 2, tag


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_tab_bar_of_phones_stays_as_it_is() -> None:
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    selectors = re.findall(r"([^{}]+?) \{", extended["ha-tab"].partition("{")[2])
    assert selectors
    assert all(":not([narrow])" in selector for selector in selectors)
    assert extended["hass-tabs-subpage"].count("#tabbar") == extended["hass-tabs-subpage"].count(":not(.bottom-bar)")


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_toggle_groups_are_the_same_segmented_control_as_tabs() -> None:
    """Regression: UI and YAML mode were a solid and a tinted blue button joined together."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    group = extended["ha-button-toggle-group"]
    assert group.startswith("@container style(--themes-tab-track-background) {")
    assert "wa-button-group::part(base) { background: var(--themes-tab-track-background);" in group
    assert "ha-button[appearance=accent]::before { background: var(--themes-tab-active-background);" in group
    for name in ("padding", "height:", " width:", "flex", "pointer-events", "margin"):
        assert name not in group, name
    assert joined("ha-icon-button-group")[":host"] == {
        "background-color": "var(--themes-tab-track-background, #8b91971a)"
    }


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_bordered_and_destructive_buttons_use_the_theme_only_while_it_declares_them() -> None:
    """Regression: buttons mixed outlines, tints and solid red, and the player picker looked like the main action."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    for tag in ("ha-button", "ha-outlined-icon-button", "ha-bar-media-player"):
        assert extended[tag].startswith("@container style(--themes-button-secondary-background) {"), tag
        assert "border-color: var(--themes-button-secondary-border-color);" in extended[tag], tag
        buttons = extended[tag].partition("@container style(--themes-media-idle-controls-display)")[0]
        for name in ("padding", "height:", " width:", "pointer-events", "display"):
            assert name not in buttons, f"{tag} {name}"
    destructive = extended["ha-button"].partition("@container style(--themes-button-destructive-background) {")[2]
    assert ":host([variant=danger][appearance~=accent])" in destructive
    assert "--wa-color-on-loud: var(--themes-button-destructive-color);" in destructive


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_media_browser_takes_its_look_from_the_theme_and_falls_back_to_stock() -> None:
    """Regression: the Media page had its own light blue, square picture corners and rows without a surface."""
    assert joined("ha-media-player-browse") == {
        ".child .icon": {"color": "var(--themes-media-icon-color, rgb(0, 169, 247))"},
        "ha-card .image": {"border-radius": "var(--themes-media-image-border-radius, var(--ha-border-radius-sm))"},
        ".header-content .img": {"border-radius": "var(--themes-media-cover-border-radius, 2px)"},
    }
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    rows = extended["ha-media-player-browse-list-item"]
    assert rows.startswith("@container style(--themes-media-list-background) {")
    assert "background: var(--themes-media-list-background);" in rows
    for name in ("padding", "height:", " width:", "margin"):
        assert name not in rows, name


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_lists_draw_lines_between_rows_only_while_the_theme_asks_for_it() -> None:
    """Regression: the lists of Settings and Profile had no lines, unlike the list of the Media page."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    lists = extended["ha-list-base"]
    assert lists.startswith("@container style(--themes-list-separator-color) and (not style(--ha-list-gap))")
    assert ":nth-last-child(1 of [ha-list-item])" in lists
    assert "[role=option]" in lists
    rows = extended["ha-list-item-base"]
    assert "solid var(--themes-list-separator-color);" in rows
    assert "::slotted(ha-icon-next) { color: var(--themes-list-chevron-color); }" in rows
    drawn = rows.partition("@container style(--nth-list-line) {")[2].partition("@container")[0]
    for name in ("padding", "height:", "margin", "display"):
        assert name not in drawn, name
    assert "--nth-list-line: 1;" in extended["ha-media-player-browse-list-item"]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
@pytest.mark.parametrize("tag", ["ha-sidebar", "ha-config-integration-page", "ha-picker-combo-box", "hui-map-overview"])
def test_navigation_menus_and_lists_with_lines_of_their_own_get_no_second_line(tag: str) -> None:
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    assert extended[tag] == "ha-list-base, ha-list-nav { --nth-list-plain: 1; }"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_button_in_a_card_title_keeps_a_distance_from_the_first_row() -> None:
    """Regression: Show map on the Bluetooth page touched the highlight of the row below it."""
    assert joined("bluetooth-config-dashboard")[".network-card .card-header"] == {
        "padding-bottom": "var(--themes-card-header-gap, var(--ha-space-2))"
    }
    assert joined("ha-config-device-page")[".card-header"] == {
        "padding-bottom": "var(--themes-card-header-gap, var(--ha-space-3))"
    }


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_position_slider_is_centred_while_nothing_plays() -> None:
    """Regression: an empty row of buttons pushed the slider below the label and the player button."""
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    bar = extended["ha-bar-media-player"].partition("style(--themes-media-idle-controls-display) {")[2]
    assert ".controls:not(:has(*)) { display: var(--themes-media-idle-controls-display); }" in bar
    assert bar.count(":host(:not([narrow]))") == 2


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_disabled_button_is_not_dimmed_twice() -> None:
    extended = run("system-ui")["extended"]
    assert isinstance(extended, dict)
    assert ":host([disabled]) { opacity: 1; }" in extended["ha-button"]


GLYPH_HARNESS = """
const [script, kind] = process.argv.slice(1);
const BLUE = [0, 169, 247, 255];
const PICTURES = { glyph: [[2, 171, 248, 255], [0, 0, 0, 0]], logo: [[2, 171, 248, 255], [200, 30, 30, 255]],
  empty: [[0, 0, 0, 0]], broken: [], remote: [[2, 171, 248, 255]] };
const loaded = [];
class CSSStyleSheet { cssRules = []; replaceSync() {} insertRule(rule) { this.cssRules.push(rule); } }
class Image { async decode() { loaded.push(this.src); if (kind === "broken") throw new Error("broken"); } }
const context = () => ({
  data: [], fillRect(x, y, w, h) { for (let i = 0; i < w * h; i += 1) this.data.push(...BLUE); },
  drawImage(picture, x, y, w, h) {
    for (let i = 0; i < w * h; i += 1) this.data.push(...PICTURES[kind][i % PICTURES[kind].length]);
  },
  getImageData() { return { data: this.data }; },
});
class Thumbnail { updated() { this.native = true; } }
const icon = { selectorText: ".child .icon", style: { getPropertyValue: () => "rgb(0, 169, 247)", setProperty() {} } };
const Browse = class { static elementStyles = [{ styleSheet: { cssRules: [icon], insertRule() {} } }]; };
const parts = { "ha-media-browser-thumbnail": Thumbnail, "ha-media-player-browse": Browse };
Object.assign(globalThis, {
  CSSStyleSheet, Image, window: {}, location: { href: "http://home.invalid/media", origin: "http://home.invalid" },
  CanvasRenderingContext2D: class { get font() { return ""; } set font(value) {} },
  MutationObserver: class { observe() {} },
  getComputedStyle: () => ({ backgroundSize: "40%", getPropertyValue: () => "" }),
  customElements: { whenDefined: (name) => (parts[name] ? Promise.resolve(parts[name]) : new Promise(() => {})) },
  document: { documentElement: {}, head: { appendChild() {} }, createElement: () => ({ getContext: context }) },
});
(0, eval)(require("node:fs").readFileSync(script, "utf8"));
setTimeout(() => {
  const host = kind === "remote" ? "http://brands.invalid" : "";
  const props = {};
  const image = { style: {
    backgroundImage: `url("${host}/icon.png")`, setProperty: (name, value) => { props[name] = value; },
  } };
  const thumbnail = Object.assign(new Thumbnail(), { renderRoot: { querySelector: () => image } });
  thumbnail.updated(new Map());
  thumbnail.updated(new Map());
  const bare = Object.assign(new Thumbnail(), { renderRoot: { querySelector: () => null } });
  bare.updated(new Map());
  const report = () => ({ native: thumbnail.native && bare.native, props, loads: loaded.length });
  setTimeout(() => console.log(JSON.stringify(report())), 20);
});
"""


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
@pytest.mark.parametrize(
    ("kind", "themed", "loads"),
    [("glyph", True, 1), ("logo", False, 1), ("empty", False, 1), ("broken", False, 1), ("remote", False, 0)],
)
def test_only_the_media_icons_of_home_assistant_take_the_theme_colour(kind: str, themed: bool, loads: int) -> None:
    """Logos of other products keep their colours, and no picture is read from another server or read twice."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", GLYPH_HARNESS, str(SCRIPT), kind], capture_output=True, check=True, text=True, timeout=30
    )
    expected = {"--nth-glyph-size": "40%", "--nth-glyph": 'url("/icon.png")'} if themed else {}
    assert json.loads(result.stdout) == {"native": True, "props": expected, "loads": loads}


PANEL_HARNESS = """
const [script, radius, colour, late] = process.argv.slice(1);
const PAGE = "rgb(1, 1, 1)";
const observers = new Map();
const makeStyle = () => ({
  props: {}, setProperty(name, value, priority) { this.props[name] = `${value} ${priority}`; },
});
class HTMLElement {
  localName = "x-panel"; style = makeStyle(); background = "";
  append() {}
  remove() {}
}
class CSSStyleSheet { replaceSync() {} }
class Host extends HTMLElement { background = PAGE; appendChild(node) { return node; } }
const token = { value: radius };
const root = {};
Object.assign(globalThis, {
  HTMLElement, CSSStyleSheet, window: {},
  CanvasRenderingContext2D: class { get font() { return ""; } set font(value) {} },
  MutationObserver: class {
    constructor(callback) { this.callback = callback; }
    observe(target) { observers.set(target, this.callback); }
  },
  getComputedStyle: (element) => ({
    backgroundColor: element.isPage ? PAGE : element.background,
    getPropertyValue: (name) => (name === "--themes-field-border-radius" ? token.value : ""),
  }),
  customElements: {
    whenDefined: (name) => (name === "ha-panel-custom" ? Promise.resolve(Host) : new Promise(() => {})),
  },
  document: {
    documentElement: root, head: { appendChild() {} },
    createElement: () => Object.assign(new HTMLElement(), { isPage: true }),
  },
});
(0, eval)(require("node:fs").readFileSync(script, "utf8"));
setTimeout(() => {
  const host = new Host();
  const panel = new HTMLElement();
  panel.background = colour === "page" ? PAGE : "rgb(9, 9, 9)";
  panel.shadowRoot = { adoptedStyleSheets: ["own"] };
  const returned = host.appendChild(panel) === panel;
  const first = panel.style.props.background ?? null;
  if (late) { panel.background = PAGE; observers.get(panel)(); }
  const [own, controls] = panel.shadowRoot.adoptedStyleSheets;
  const disabled = controls.disabled;
  token.value = "";
  observers.get(root)();
  console.log(JSON.stringify({
    returned, own, first, last: panel.style.props.background ?? null, disabled, afterSwitch: controls.disabled,
  }));
});
"""


def run_panel(radius: str, colour: str, late: str = "") -> dict[str, object]:
    """Add a custom panel to its host and return what the script changed on it."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", PANEL_HARNESS, str(SCRIPT), radius, colour, late],
        capture_output=True,
        check=True,
        text=True,
        timeout=30,
    )
    parsed: dict[str, object] = json.loads(result.stdout)
    return parsed


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_panel_with_the_flat_page_colour_shows_the_wallpaper() -> None:
    """Regression: panels of Marketplace integrations stayed flat grey, unlike every page of Home Assistant."""
    result = run_panel("12px", "page")
    assert result["returned"] is True
    assert result["own"] == "own"
    assert result["first"] == "none important"
    assert result["disabled"] is False


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_panel_with_its_own_background_keeps_it() -> None:
    assert run_panel("12px", "own")["last"] is None


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_panel_that_sets_its_style_late_is_covered() -> None:
    result = run_panel("12px", "own", "late")
    assert (result["first"], result["last"]) == (None, "none important")


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_panel_controls_stay_stock_without_the_theme_tokens() -> None:
    """The control rules have no stock value to fall back to, so a theme without the tokens switches them off."""
    assert run_panel("", "page")["disabled"] is True
    assert run_panel("12px", "page")["afterSwitch"] is True
