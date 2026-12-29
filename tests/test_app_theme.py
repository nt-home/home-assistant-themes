"""Behaviour of the app theme script, run in Node.js with a minimal DOM."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent / "custom_components" / "home_assistant_themes" / "frontend" / "app-theme.js"
)
NODE = shutil.which("node")

# The framed app is invented: the script must find its parts by the library and by its rules, never by a name.
HARNESS = """
const [script, kind] = process.argv.slice(1);
const theme = new Map([
  ["--ha-font-family-body", "Theme Sans"], ["--ha-border-radius-md", "12px"], ["--wa-color-danger-on-loud", "white"],
]);
const mode = { content: "dark", header: "rgb(255, 255, 255)" };
const listeners = {};
const asked = [];
Object.assign(globalThis, {
  CustomEvent: class { constructor(type) { this.type = type; } },
  MutationObserver: class {
    constructor(callback) { this.callback = callback; }
    observe() { classChanged = this.callback; }
  },
  addEventListener: (type, listener) => { listeners[type] = listener; },
  dispatchEvent: (event) => asked.push(event.type),
  matchMedia: () => ({ matches: true }),
  getComputedStyle: () => ({ color: mode.header, getPropertyValue: (name) => theme.get(name) ?? "" }),
  document: {
    documentElement: {}, body: { append() {} },
    querySelector: () => (mode.content === null ? null : { content: mode.content }),
    createElement: () => ({ style: {}, remove() {} }),
  },
});
let classChanged;
(0, eval)(require("node:fs").readFileSync(script, "utf8"));

const makeRule = (selectorText, values) => {
  const map = new Map(Object.entries(values));
  return { selectorText, map, style: {
    [Symbol.iterator]: () => map.keys(),
    getPropertyValue: (name) => map.get(name) ?? "", setProperty: (name, value) => map.set(name, value),
  } };
};
const makeSheet = (...cssRules) => ({ cssRules, insertRule: (text, index) => cssRules.splice(index, 0, { text }) });
const outline = {
  "border-radius": "var(--wa-border-radius-l)",
  border: "var(--wa-border-width-s) solid var(--wa-color-surface-border)",
};
const rules = {
  bar: makeRule(".shop-toolbar", { background: "var(--shop-tint)" }),
  dialog: makeRule("shop-dialog::part(header), wa-dialog::part(header)", { background: "var(--shop-tint)" }),
  otherBar: makeRule(".plain-header", { background: "pink" }),
  button: makeRule(".buy-button", { background: "var(--shop-tint)" }),
  card: makeRule(".item-card", outline),
  pane: makeRule(".side-card", { ...outline, "border-radius": "var(--side-radius, var(--wa-border-radius-l))" }),
  badge: makeRule(".menu-badge", { "box-shadow": "0 0 0 2px var(--shop-tint)" }),
  editor: makeRule(".cm-content", {}),
  capsule: makeRule(".shop-btn", { "border-radius": "var(--wa-border-radius-m)" }),
  ownShape: makeRule(".round-btn", { "border-radius": "50%" }),
  ghost: makeRule(".shop-btn--ghost", { background: "transparent", "border-color": "var(--wa-color-surface-border)" }),
  ghostHover: makeRule(".shop-btn--ghost:hover", { background: "pink", "border-color": "var(--shop-line)" }),
  tinted: makeRule(".shop-btn--tint", { background: "pink", "border-color": "var(--wa-color-surface-border)" }),
};
const later = makeRule(".list-header", { "background-color": "var(--primary-color)" });
const sheet = makeSheet(...Object.values(rules));
class Page { static elementStyles = [{ styleSheet: sheet }]; static elementProperties = new Map([["_darkMode", {}]]); }
class Later { static elementStyles = [{ styleSheet: makeSheet(later) }]; }
const app = Object.assign(new Page(), { localName: "shop-page", _darkMode: false, shadowRoot: null });

const classes = new Set(["wa-light"]);
const classList = {
  contains: (name) => classes.has(name),
  toggle: (name, on) => { if (on) classes.add(name); else classes.delete(name); },
};
const values = new Map([["--wa-shadow-m", "stale"]]);
const nativeAttach = function attachShadow() { return "root"; };
class MediaQueryList extends EventTarget { get matches() { return false; } }
class MediaQueryListEvent extends Event {
  constructor(type, init) { super(type); this.matches = init.matches; }
}
class ViewElement {}
ViewElement.prototype.attachShadow = nativeAttach;
const view = {
  MediaQueryList, MediaQueryListEvent, Element: ViewElement,
  matchMedia: () => new MediaQueryList(),
  customElements: { get: () => Page },
  getComputedStyle: () => ({ getPropertyValue: () => (kind === "other" ? "" : "#fff") }),
  document: {
    styleSheets: [makeSheet(makeRule(":root", {
      "--shop-tint": "var(--primary-color, #009)", "--shop-ink": "var(--text-primary-color, #fff)",
    }))],
    querySelectorAll: () => [app],
    body: { style: {}, children: [app] },
    documentElement: { classList, style: {
      setProperty: (name, value) => values.set(name, value), removeProperty: (name) => values.delete(name),
    } },
  },
};
if (kind === "restyled") Page.elementStyles = undefined;
const announce = () => listeners["nth-iframe-themed"]({ detail: { frame: { contentWindow: view } } });
announce();
const scheme = view.matchMedia("(prefers-color-scheme: dark)");
const width = view.matchMedia("(max-width: 900px)");
const heard = [];
scheme.addEventListener("change", (event) => heard.push(event.matches));
const state = () => ({ dark: app._darkMode, classes: [...classes], logo: values.get("--nth-logo-filter") ?? null });
const first = state();
ViewElement.prototype.attachShadow.call(new Later());
classes.clear(); classes.add("wa-light"); app._darkMode = false;
classChanged?.();
const enforced = state();
scheme.dispatchEvent(new MediaQueryListEvent("change", { matches: false }));
const query = [scheme.matches, width.matches, scheme instanceof MediaQueryList];
mode.content = "light"; mode.header = "rgb(0, 0, 0)";
announce();
const second = state();
const read = (rule) => Object.fromEntries(rule.map);
console.log(JSON.stringify({
  asked, first, enforced, second, heard, query, values: Object.fromEntries(values),
  font: view.document.body.style.fontFamily ?? null, attach: ViewElement.prototype.attachShadow === nativeAttach,
  rules: Object.fromEntries(Object.entries({ ...rules, later }).map(([name, rule]) => [name, read(rule)])),
  added: sheet.cssRules.filter((rule) => rule.text).map((rule) => rule.text),
}));
"""


def run(kind: str = "library") -> dict[str, object]:
    """Announce a themed frame to the script and return what it changed in the framed app."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", HARNESS, str(SCRIPT), kind], capture_output=True, check=True, text=True, timeout=30
    )
    parsed: dict[str, object] = json.loads(result.stdout)
    return parsed


def rules_of(result: dict[str, object]) -> dict[str, dict[str, str]]:
    """Return the style rules of the framed app after the run."""
    rules = result["rules"]
    assert isinstance(rules, dict)
    return rules


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_an_app_with_the_library_takes_the_values_of_the_theme() -> None:
    """Regression: framed apps kept their own fonts, corners and status colours under every theme."""
    result = run()
    assert result["asked"] == ["nth-iframe-theme-request"]
    values = result["values"]
    assert isinstance(values, dict)
    assert values["--wa-font-family-body"] == "Theme Sans"
    assert values["--wa-border-radius-m"] == "12px"
    assert values["--wa-color-danger-on-loud"] == "white"
    assert "--wa-shadow-m" not in values
    assert result["font"] == "var(--wa-font-family-body)"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_bars_in_the_accent_colour_become_the_bar_of_the_theme() -> None:
    result = run()
    rules = rules_of(result)
    assert "var(--app-header-background-color)" in rules["bar"]["background"]
    assert rules["bar"]["--shop-ink"] == "var(--app-header-text-color)"
    assert rules["dialog"]["background"] == "none"
    assert rules["dialog"]["--shop-ink"] == "var(--primary-text-color)"
    assert "var(--app-header-background-color)" in rules["later"]["background"]
    assert rules["badge"]["box-shadow"] == "none"
    assert rules["otherBar"] == {"background": "pink"}
    assert rules["button"] == {"background": "var(--shop-tint)"}
    added = result["added"]
    assert isinstance(added, list)
    assert added[0] == ":is(.shop-toolbar) img { filter: var(--nth-logo-filter, none); }"
    assert added[1].startswith(".cm-editor ")


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_cards_take_the_shape_of_the_theme_and_panes_do_not() -> None:
    """Regression: full-height panes named like cards got round corners with gaps between them."""
    rules = rules_of(run())
    assert rules["card"]["border-radius"] == "var(--ha-card-border-radius, var(--wa-border-radius-l))"
    assert rules["card"]["border-color"] == "var(--ha-card-border-color, var(--wa-color-surface-border))"
    assert "border-color" not in rules["pane"]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_buttons_an_app_draws_itself_match_the_buttons_of_home_assistant() -> None:
    """Regression: framed apps showed rounded rectangles and outlines beside the capsules of Home Assistant."""
    rules = rules_of(run())
    assert rules["capsule"]["border-radius"] == (
        "var(--ha-button-border-radius, var(--ha-border-radius-pill, var(--wa-border-radius-m)))"
    )
    assert rules["ghost"] == {
        "background": "var(--themes-button-secondary-background, transparent)",
        "border-color": "var(--themes-button-secondary-border-color, var(--wa-color-surface-border))",
    }
    assert rules["ghostHover"] == {
        "background": "var(--themes-button-secondary-hover-background, pink)",
        "border-color": "var(--themes-button-secondary-border-color, var(--shop-line))",
    }
    assert rules["ownShape"] == {"border-radius": "50%"}
    assert rules["tinted"] == {"background": "pink", "border-color": "var(--wa-color-surface-border)"}


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_an_app_follows_the_mode_of_home_assistant() -> None:
    """Regression: apps followed the operating system, so a light Home Assistant could frame a dark app."""
    result = run()
    dark = {"dark": True, "classes": ["wa-dark"], "logo": "none"}
    assert result["first"] == dark
    assert result["enforced"] == dark
    assert result["second"] == {"dark": False, "classes": ["wa-light"], "logo": "brightness(0)"}
    assert result["query"] == [True, False, True]
    assert result["heard"] == [False]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_an_app_without_the_library_is_left_alone() -> None:
    """Fonts and sizes broke the layout of such pages, so they reach apps with the library only."""
    result = run("other")
    assert result["values"] == {"--wa-shadow-m": "stale"}
    assert result["font"] is None
    assert result["added"] == []
    assert result["attach"] is True
    assert result["query"] == [False, False, True]
    assert rules_of(result)["bar"] == {"background": "var(--shop-tint)"}


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_components_without_a_style_list_do_not_break_the_script() -> None:
    values = run("restyled")["values"]
    assert isinstance(values, dict)
    assert values["--wa-font-family-body"] == "Theme Sans"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_bar_never_traps_its_menu() -> None:
    """Regression: a filter or transform on a bar would hold a fixed menu inside it and cut it off."""
    bar = rules_of(run())["bar"]
    assert not {"backdrop-filter", "filter", "transform", "contain", "will-change"} & set(bar)


def test_the_script_carries_no_design_value() -> None:
    """Every colour and size comes from the active theme."""
    code = re.sub(r"//.*", "", SCRIPT.read_text(encoding="utf-8"))
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\b\d+(\.\d+)?(px|rem|em)\b", code)
