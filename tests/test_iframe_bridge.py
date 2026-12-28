"""Behaviour of the iframe theme bridge, run in Node.js with a minimal DOM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

BRIDGE = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "home_assistant_themes"
    / "frontend"
    / "iframe-theme.js"
)
NODE = shutil.which("node")

# Frames are plain objects; ``add`` stands for a mutation record and ``load`` for the browser's load event.
HARNESS = """
const observers = [];
const makeStyle = (values) => Object.assign([], {
  getPropertyValue: (name) => values.get(name) ?? "",
  setProperty: (name, value) => values.set(name, value),
  removeProperty: (name) => values.delete(name),
});
const theme = new Map([["--primary-color", "red"]]);
class HTMLIFrameElement {
  nodeType = 1; isConnected = true; reads = 0; style = {}; colours = new Map();
  document = { documentElement: { style: makeStyle(this.colours) }, getElementById: () => ({}) };
  get contentDocument() { this.reads += 1; return this.document; }
  addEventListener(type, listener) { this.load = listener; }
  querySelectorAll() { return []; }
}
const announced = [];
const requests = [];
Object.assign(globalThis, {
  HTMLIFrameElement,
  CustomEvent: class { constructor(type, init) { Object.assign(this, { type }, init); } },
  addEventListener: (type, listener) => requests.push([type, listener]),
  dispatchEvent: (event) => announced.push(event.type),
  Node: { DOCUMENT_NODE: 9, ELEMENT_NODE: 1, DOCUMENT_FRAGMENT_NODE: 11 },
  Element: class { attachShadow() {} },
  MutationObserver: class { constructor(callback) { observers.push(callback); } observe() {} },
  getComputedStyle: () => ({ getPropertyValue: (name) => theme.get(name) ?? "", colorScheme: "light" }),
  requestAnimationFrame: (callback) => callback(),
  document: {
    nodeType: 9, querySelector: () => ({ content: "dark" }),
    documentElement: { nodeType: 1, style: makeStyle(theme), querySelectorAll: () => [] },
  },
});
(0, eval)(require("node:fs").readFileSync(process.argv[1], "utf8"));
const [themeChanged, nodesChanged] = observers;
const add = (frame) => nodesChanged([{ addedNodes: [frame] }]);
const change = (colour) => { theme.set("--primary-color", colour); themeChanged(); };
const colour = (frame) => frame.colours.get("--primary-color");

const cached = new HTMLIFrameElement();
add(cached);
const first = colour(cached);
cached.isConnected = false;
change("blue");
cached.isConnected = true;
cached.load();
const reattached = colour(cached);
change("green");
const switched = colour(cached);

const closed = new HTMLIFrameElement();
add(closed);
closed.isConnected = false;
add(new HTMLIFrameElement());
closed.isConnected = true;
closed.reads = 0;
change("black");
const closedReads = closed.reads;
announced.length = 0;
const [[requestType, onRequest]] = requests;
onRequest();
const scheme = [cached.colours.get("color-scheme"), cached.style.colorScheme];
console.log(JSON.stringify({
  first, reattached, switched, closedReads, scheme, requestType, answered: [...new Set(announced)],
}));
"""


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
def test_bridge_follows_reattached_frames_and_releases_closed_ones() -> None:
    """Regression: a re-attached frame kept the old theme and closed frames were held until a theme change."""
    assert NODE is not None
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", HARNESS, str(BRIDGE)], capture_output=True, check=True, text=True, timeout=30
    )
    assert json.loads(result.stdout) == {
        "first": "red",
        "reattached": "blue",
        "switched": "green",
        "closedReads": 0,
        "scheme": ["dark", "dark"],
        "requestType": "nth-iframe-theme-request",
        "answered": ["nth-iframe-themed"],
    }
