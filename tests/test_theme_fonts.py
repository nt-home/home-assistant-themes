"""Behaviour of the theme font script, run in Node.js with a minimal DOM."""

from __future__ import annotations

import json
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
const [script, family, method, styles] = process.argv.slice(1);
const style = { getPropertyValue: (name) => (name === "--ha-font-family-body" ? family : "") };
const added = [];
class CanvasRenderingContext2D {
  #font = "";
  get font() { return this.#font; }
  set font(value) { this.#font = value; }
}
class CSSStyleSheet { replaceSync(text) { this.text = text; } }
class Table { static elementStyles = styles === "list" ? ["stock"] : undefined; }
class Chart {}
Chart.prototype[method] = function (received) {
  return {
    color: "kept", own: received === style, textStyle: { color: "red", fontFamily: "Roboto, Noto, sans-serif" },
  };
};
Object.assign(globalThis, {
  CanvasRenderingContext2D,
  CSSStyleSheet,
  getComputedStyle: () => style,
  customElements: { whenDefined: async (name) => (name === "ha-data-table" ? Table : Chart) },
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
  table: Table.elementStyles?.map((sheet) => sheet.text ?? sheet) ?? null,
})));
"""


def run(family: str, method: str = "_createTheme", styles: str = "list") -> dict[str, object]:
    """Run the script with a theme font and return what the page, the canvas and the chart use."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", HARNESS, str(SCRIPT), family, method, styles],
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
    result.pop("table")
    assert result == {
        "css": [
            "body { font-family: var(--ha-font-family-body, Roboto, Noto, sans-serif);"
            " font-size: var(--ha-font-size-m, 1rem); }"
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


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_table_rows_take_size_and_spacing_from_the_theme() -> None:
    """Regression: rows ignored the text size of the theme. The fallback equals the stock 0.875rem at the stock 14px."""
    table = run("system-ui")["table"]
    assert isinstance(table, list)
    stock, added = table
    assert stock == "stock"
    assert "font-size: var(--themes-table-font-size, calc(var(--ha-font-size-m, 1rem) * 0.875));" in added
    assert "letter-spacing: var(--themes-table-letter-spacing, 0.0178571429em);" in added
    assert "letter-spacing: var(--themes-table-letter-spacing, 0.0071428571em);" in added


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_table_rows_are_at_least_as_high_as_the_theme_asks() -> None:
    """Regression: rows kept heights of 44 to 60 px. A page that needs more keeps its own height."""
    table = run("system-ui")["table"]
    assert isinstance(table, list)
    height = "max(var(--themes-table-row-height, 0px), var(--data-table-row-height, 52px))"
    assert f".mdc-data-table__row, .group-header {{ height: {height}; }}" in table[1]
    assert f"lit-virtualizer.grouped {{ scroll-padding-top: {height}; }}" in table[1]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_table_without_a_style_list_stays_untouched() -> None:
    """A Home Assistant update that stores styles differently must not break its tables."""
    result = run("system-ui", styles="none")
    assert result["table"] is None
    assert result["measured"] == "12px system-ui"
