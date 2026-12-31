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

# An invented app with a light and a dark palette of its own. The kinds change one thing each: "single" has one palette
# only, "opaque" a style sheet that cannot be read, "media" no mode attribute, "toolkit" fixed toolkit colours,
# "saved" a stored dark mode and "plain" a theme without code colours, "sizes" least sizes of text.
PALETTE_HARNESS = """
const [script, kind] = process.argv.slice(1);
const theme = new Map(Object.entries({
  "--primary-background-color": "rgb(200, 200, 200)", "--card-background-color": "rgb(255, 255, 255)",
  "--secondary-background-color": "rgb(220, 220, 220)", "--divider-color": "rgb(120, 120, 120)",
  "--primary-text-color": "rgb(1, 1, 1)", "--secondary-text-color": "rgb(90, 90, 90)",
  "--primary-color": "rgb(0, 0, 250)", "--text-primary-color": "rgb(254, 254, 254)",
  "--app-header-background-color": "rgba(100, 100, 100, 0.5)", "--app-header-text-color": "rgb(3, 3, 3)",
  "--sidebar-background-color": "rgb(240, 240, 240)", "--sidebar-text-color": "rgb(4, 4, 4)",
  "--ha-dialog-surface-background": "rgb(250, 250, 250)", "--error-color": "rgb(200, 0, 0)",
  "--ha-font-family-body": "Theme Sans", "--ha-font-family-code": "Theme Mono", "--ha-border-radius-pill": "99px",
  "--codemirror-keyword": "rgb(9, 9, 9)", "--codemirror-string": "rgb(8, 8, 8)",
}));
if (kind === "plain") theme.delete("--codemirror-keyword");
if (["sizes", "toolkit"].includes(kind)) {
  theme.set("--themes-app-caption-size", "12px").set("--themes-app-code-size", "15px");
  theme.set("--ha-font-weight-normal", "400").set("--ha-space-2", "8px");
}
const mode = { content: "light" };
const listeners = {};
const watched = [];
const resolve = (value) => {
  const [, name] = /^var\\((.+)\\)$/.exec(value) ?? [];
  const colour = name ? theme.get(name) ?? "rgb(0, 0, 0)" : value;
  const hex = /^#(..)(..)(..)$/.exec(colour);
  return hex ? `rgb(${hex.slice(1).map((part) => parseInt(part, 16)).join(", ")})` : colour;
};
const probe = () => ({
  style: { set color(value) { if (/^(#|rgb|var|oklch)/.test(value)) this.value = value; }, get color() {
    return this.value ?? "";
  } },
  remove() {},
});
Object.assign(globalThis, {
  CustomEvent: class { constructor(type) { this.type = type; } },
  MutationObserver: class {
    constructor(callback) { this.callback = callback; }
    observe(target, options) {
      if (target === editor) { resized = this.callback; return; }
      watched.push(options.attributeFilter); changed = this.callback;
    }
  },
  addEventListener: (type, listener) => { listeners[type] = listener; },
  dispatchEvent() {},
  matchMedia: () => ({ matches: false }),
  getComputedStyle: (element) => ({
    color: element.style ? resolve(element.style.color) : "",
    fontSize: theme.get(/var\\((.+)\\)/.exec(element.style?.fontSize)?.[1]) ?? "16px",
    getPropertyValue: (name) => theme.get(name) ?? "",
  }),
  document: {
    documentElement: {}, body: { append() {} }, querySelector: () => ({ content: mode.content }), createElement: probe,
  },
});
let changed;
let resized;
let measured = 0;
const editor = { style: { fontSize: "" }, env: { editor: { renderer: { updateFontSize: () => { measured += 1; } } } } };
(0, eval)(require("node:fs").readFileSync(script, "utf8"));

const makeRule = (selectorText, values) => {
  const map = new Map(Object.entries(values));
  return { selectorText, map, style: {
    [Symbol.iterator]: () => map.keys(), getPropertyValue: (name) => map.get(name) ?? "",
    getPropertyPriority: () => "", setProperty: (name, value) => map.set(name, value),
  } };
};
const texts = {
  tiny: makeRule(".stamp", { "font-size": "0.5em", color: "var(--text)" }),
  tinted: makeRule(".tag", { "font-size": "70%", color: "var(--accent)" }),
  large: makeRule(".title", { "font-size": "20px", color: "var(--text)" }),
  hidden: makeRule(".gap", { "font-size": "0px" }),
  keyword: makeRule(".same", { "font-size": "inherit" }),
};
const light = {
  "--bg": "#fafafa", "--surface": "#ffffff", "--surface-alt": "#eeeeee", "--text": "#616161", "--text-muted": "#757575",
  "--border": "#eeeeee", "--accent": "#03a9f4", "--accent-text": "#ffffff", "--text-primary": "#111111",
  "--nav-bg": "#03a9f4", "--nav-text": "#ffffff", "--sidebar-header": "#424242", "--sidebar-hover": "#e0e0e0",
  "--dialog-bg": "#ffffff", "--danger": "#ff0000", "--shadow-color": "#000000", "--gray-1": "#eeeeee",
  "--primary-text-emphasis": "#052c65", "--primary-bg-subtle": "#cfe2ff", "--danger-bg": "#ffdddd",
  "--mapped-text": "#111111", "--modern-text": "oklch(0.5 0 0)", "--text-size": "14px",
  "--link-text-alias": "var(--accent)",
};
const dark = { ...light,
  "--bg": "#1e1e1e", "--surface": "#2d2d2d", "--surface-alt": "#333333", "--text": "#b0b0b0",
  "--text-primary": "#eeeeee", "--sidebar-header": "#cccccc", "--sidebar-hover": "#383838", "--gray-1": "#222222",
};
if (kind === "names") {
  Object.assign(light, { "--primary-text-color": "#111111", "--text-primary-color": "#ffffff" });
  Object.assign(dark, { "--primary-text-color": "#eeeeee", "--text-primary-color": "#ffffff" });
  Object.assign(light, { "--primary-text": "#222222" });
  Object.assign(dark, { "--primary-text": "#dddddd" });
}
if (kind === "gradient") {
  theme.set("--app-header-background-color", "linear-gradient(red, blue)");
  theme.delete("--ha-dialog-surface-background");
}
const selector = kind === "media" ? ":root:not(.print)" : 'html[data-look="dark"]';
const second = makeRule(selector, dark);
const rules = [makeRule(":root", light), makeRule(":root", { "--mapped-text": "var(--primary-text-color)" })];
if (kind === "media") rules.push({ media: { mediaText: "(prefers-color-scheme: dark)" }, cssRules: [second] });
else if (kind !== "single") rules.push(second);
if (["both", "sunset"].includes(kind)) {
  rules.push({ media: { mediaText: "(prefers-color-scheme: dark)" }, cssRules: [makeRule(":root", dark)] });
}
rules.push(texts.tiny, { media: { mediaText: "print" }, cssRules: [texts.tinted] });
rules.push(texts.large, texts.hidden, texts.keyword);
const styleSheets = [{ cssRules: rules }];
if (kind === "opaque") styleSheets.unshift({ get cssRules() { throw new Error("SecurityError"); } });

const values = new Map();
const attributes = new Map(kind === "saved" ? [["data-look", "dark"]] : []);
const added = [];
let browserDark = kind !== "sunset";
const lists = [];
class MediaQueryList extends EventTarget {
  constructor() { super(); lists.push(this); this.page = view.document; }
  get matches() { return this.page === view.document && browserDark; }
}
class MediaQueryListEvent extends Event { constructor(type, init) { super(type); this.matches = init.matches; } }
const view = {
  MediaQueryList, MediaQueryListEvent, matchMedia: () => new MediaQueryList(),
  getComputedStyle: (element) => ({ fontSize: element === editor ? "12px" : "16px", getPropertyValue: () => "" }),
  document: {
    readyState: "complete", querySelectorAll: () => [editor], styleSheets,
    body: { style: {} }, head: { append: (element) => added.push(element) },
    getElementById: () => added[0] ?? null, createElement: () => ({}),
    documentElement: {
      style: { setProperty: (name, value) => values.set(name, value), removeProperty: (name) => values.delete(name) },
      getAttribute: (name) => attributes.get(name) ?? null, setAttribute: (name, value) => attributes.set(name, value),
      removeAttribute: (name) => attributes.delete(name),
    },
  },
};
if (kind === "toolkit") view.M = { Sidenav: {} };
const look = () => attributes.get("data-look") ?? null;
const announce = () => listeners["nth-iframe-themed"]({ detail: { frame: { contentWindow: view } } });
// The frame is empty at first and keeps its window when the page loads; a media query made before then goes stale.
const page = view.document;
view.document = undefined;
announce();
view.document = page;
announce();
const query = view.matchMedia("(prefers-color-scheme: dark)");
const heard = [];
query.addEventListener("change", (event) => heard.push([event.matches, look()]));
const first = [look(), query.matches];
browserDark = true;
for (const list of lists) list.dispatchEvent(new MediaQueryListEvent("change", { matches: true }));
const sunset = look();
attributes.set("data-look", "dark"); changed?.();
const enforced = look();
if (kind !== "saved") { attributes.delete("data-look"); changed?.(); }
const code = [editor.style.fontSize];
editor.style.fontSize = "20px"; resized?.();
code.push(editor.style.fontSize);
mode.content = "dark"; theme.set("--primary-text-color", "rgb(2, 2, 2)");
const before = Object.fromEntries(values);
announce();
console.log(JSON.stringify({
  values: before, first, sunset, enforced, heard, second: [look(), query.matches], text: values.get("--text") ?? null,
  texts: Object.fromEntries(Object.entries(texts).map(([name, { map }]) => [name, Object.fromEntries(map)])),
  code, measured,
  sheets: added.length, sheet: added[0]?.textContent ?? "", watched,
}));
"""


def run(kind: str = "library", harness: str = HARNESS) -> dict[str, object]:
    """Announce a themed frame to the script and return what it changed in the framed app."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", harness, str(SCRIPT), kind], capture_output=True, check=True, text=True, timeout=30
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


THEMED_PALETTE = {
    "--bg": "rgb(200, 200, 200)",
    "--surface": "rgb(255, 255, 255)",
    "--surface-alt": "rgb(220, 220, 220)",
    "--text": "rgb(1, 1, 1)",
    "--text-muted": "rgb(90, 90, 90)",
    "--border": "rgb(120, 120, 120)",
    "--accent": "rgb(0, 0, 250)",
    "--accent-text": "rgb(254, 254, 254)",
    "--text-primary": "rgb(1, 1, 1)",
    "--nav-bg": "rgb(150, 150, 150)",
    "--nav-text": "rgb(3, 3, 3)",
    "--sidebar-header": "rgb(4, 4, 4)",
    "--sidebar-hover": "rgb(220, 220, 220)",
    "--dialog-bg": "rgb(250, 250, 250)",
    "--danger": "rgb(200, 0, 0)",
}


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
@pytest.mark.parametrize("kind", ["palette", "opaque", "media"])
def test_an_app_with_its_own_palettes_takes_the_colours_of_the_theme(kind: str) -> None:
    """Regression: such apps kept a bar, an accent and surfaces of their own.

    The translucent bar is mixed with the page colour. Shadows, scales without a purpose, lengths, aliases, tinted pairs
    of a surface and its text and colours that cannot be compared keep the value of the app. An unreadable style sheet
    stops nothing.
    """
    assert run(kind, PALETTE_HARNESS)["values"] == THEMED_PALETTE


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_an_app_with_one_palette_is_left_alone() -> None:
    result = run("single", PALETTE_HARNESS)
    assert result["values"] == {}
    assert result["sheets"] == 0
    assert result["watched"] == []
    # The mode of the browser still reaches this app, and its own attribute stays.
    assert result["first"] == [None, True]
    assert result["enforced"] == "dark"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_an_app_with_its_own_palettes_follows_the_mode_of_home_assistant() -> None:
    """The browser prefers dark, Home Assistant starts light and then changes to dark."""
    result = run("palette", PALETTE_HARNESS)
    assert result["watched"] == [["data-look"]]
    assert result["first"] == [None, False]
    assert result["enforced"] == "light"
    # The app hears of the change with its own automatic setting in place, so it applies the new mode itself.
    assert result["heard"] == [[True, None]]
    # Without a rule for the preference of the browser, the app would show its light base palette.
    assert result["second"] == ["dark", True]
    assert result["text"] == "rgb(2, 2, 2)"
    assert result["sheets"] == 1


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_an_app_that_asks_the_browser_keeps_its_attribute_while_both_agree() -> None:
    result = run("both", PALETTE_HARNESS)
    assert result["first"] == ["light", False]
    assert result["second"] == [None, True]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_change_of_the_browser_alone_does_not_reach_the_app() -> None:
    """The browser turns dark in the evening while Home Assistant stays light."""
    result = run("sunset", PALETTE_HARNESS)
    assert result["sunset"] == "light"
    heard = result["heard"]
    assert isinstance(heard, list)
    # The app hears only of the later change of Home Assistant.
    assert heard == [[True, None]]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_names_of_home_assistant_keep_their_meaning() -> None:
    """Regression: the main text and the text on the accent colour were swapped, which gave white text on white."""
    values = run("names", PALETTE_HARNESS)["values"]
    assert isinstance(values, dict)
    assert values["--primary-text-color"] == "rgb(1, 1, 1)"
    assert values["--text-primary-color"] == "rgb(254, 254, 254)"
    assert values["--primary-text"] == "rgb(1, 1, 1)"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_missing_surface_or_a_gradient_falls_back_to_the_card() -> None:
    values = run("gradient", PALETTE_HARNESS)["values"]
    assert isinstance(values, dict)
    assert values["--nav-bg"] == "rgb(255, 255, 255)"
    assert values["--dialog-bg"] == "rgb(255, 255, 255)"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_the_saved_mode_of_an_app_returns_when_home_assistant_matches_it() -> None:
    result = run("saved", PALETTE_HARNESS)
    assert result["first"] == ["light", False]
    assert result["heard"] == [[True, "dark"]]
    assert result["second"] == ["dark", True]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_toolkit_rules_reach_only_apps_with_the_toolkit() -> None:
    """The class names are common, so another toolkit would get wrong buttons and dialogs."""
    toolkit = str(run("toolkit", PALETTE_HARNESS)["sheet"])
    assert ".btn-floating):not(.disabled, [disabled]) { background-color: rgb(0, 0, 250) !important;" in toolkit
    assert ".btn-flat) { border-radius: 99px !important; text-transform: none !important; }" in toolkit
    assert ".btn" not in str(run("palette", PALETTE_HARNESS)["sheet"])


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_code_editor_takes_the_code_colours_as_a_whole() -> None:
    """A theme without code colours must not mix its surfaces with the syntax colours of the editor."""
    themed = str(run("palette", PALETTE_HARNESS)["sheet"])
    assert ".ace_editor { background-color: rgb(255, 255, 255) !important; color: rgb(2, 2, 2) !important; }" in themed
    assert ".ace_string { color: rgb(8, 8, 8) !important; }" in themed
    plain = str(run("plain", PALETTE_HARNESS)["sheet"])
    assert ".ace_string" not in plain
    assert ".ace_editor { background-color" not in plain
    for sheet in (themed, plain):
        assert ".ace_editor { font-family: Theme Mono !important; }" in sheet


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_small_text_grows_to_a_caption() -> None:
    """Regression: a framed app wrote its timestamps at half the text size, about 7 px (AD-020)."""
    result = run("sizes", PALETTE_HARNESS)
    raised = "max({0}, var(--themes-app-caption-size, {0}))"
    assert result["texts"] == {
        "tiny": {
            "font-size": raised.format("0.5em"),
            "font-weight": "var(--ha-font-weight-normal)",
            "color": "var(--secondary-text-color)",
        },
        "tinted": {
            "font-size": raised.format("70%"),
            "font-weight": "var(--ha-font-weight-normal)",
            "color": "var(--accent)",
        },
        "large": {"font-size": raised.format("20px"), "color": "var(--text)"},
        "hidden": {"font-size": "0px"},
        "keyword": {"font-size": "inherit"},
    }
    values = result["values"]
    assert isinstance(values, dict)
    assert values["--themes-app-caption-size"] == "12px"


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_code_has_a_least_size_and_a_larger_choice_is_kept() -> None:
    result = run("sizes", PALETTE_HARNESS)
    raised = "max({0}, var(--themes-app-code-size, {0}))"
    assert result["code"] == [raised.format("12px"), raised.format("20px")]
    # The editor places its cursor by the measured width of a character, so it measures after each change.
    assert result["measured"] == 2


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_a_theme_without_sizes_leaves_the_text_of_an_app_alone() -> None:
    result = run("palette", PALETTE_HARNESS)
    texts = result["texts"]
    assert isinstance(texts, dict)
    assert texts["tiny"] == {"font-size": "0.5em", "color": "var(--text)"}
    assert result["code"] == ["", "20px"]


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_rows_of_the_toolkit_grow_with_their_text() -> None:
    """Regression: a fixed row height cut off the second line of a larger timestamp."""
    assert "li > a { height: auto !important; padding-bottom: 8px !important; }" in str(
        run("toolkit", PALETTE_HARNESS)["sheet"]
    )


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_parts_without_a_theme_value_get_no_rule() -> None:
    sheet = str(run("toolkit", PALETTE_HARNESS)["sheet"])
    assert "undefined" not in sheet
    assert ": !important" not in sheet
    assert "{  }" not in sheet
    assert ".toast" not in sheet


def test_the_script_carries_no_design_value() -> None:
    """Every colour and size comes from the active theme."""
    code = re.sub(r"//.*", "", SCRIPT.read_text(encoding="utf-8"))
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\b\d+(\.\d+)?(px|rem|em)\b", code)
