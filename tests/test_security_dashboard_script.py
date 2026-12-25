"""Behaviour of the Security dashboard script, run in Node.js with a minimal DOM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "home_assistant_themes"
    / "frontend"
    / "security-dashboard.js"
)
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is not installed")

HARNESS = """
const [script, input] = process.argv.slice(1);
const { hass, labels, native, saved, updates } = JSON.parse(input);
const defined = new Map();
const created = [];
const received = [];
if (native) defined.set("security-view-strategy", {
  generate: async (config) => { received.push(config); return native; },
});
Object.assign(globalThis, {
  HTMLElement: class { replaceChildren(child) { this.child = child; } },
  customElements: {
    get: (name) => defined.get(name),
    define: (name, element) => {
      if (defined.has(name)) throw new Error(`${name} is already defined`);
      defined.set(name, element);
    },
    whenDefined: (name) => (defined.has(name) ? Promise.resolve(defined.get(name)) : new Promise(() => {})),
  },
  // The wait for the native strategy ends at once.
  setTimeout: (callback) => setImmediate(callback),
  window: { loadCardHelpers: async () => ({
    createCardElement: (config) => { created.push(config); return { config }; },
  }) },
});
console.warn = () => {};
const load = () => (0, eval)(require("node:fs").readFileSync(script, "utf8"));
load();
load();
hass.localize = (key) => key.split(".").pop();
hass.loadBackendTranslation = async () => (key) => key.split(".").pop();
hass.callWS = async () => { if (saved === "denied") throw new Error("denied"); return { value: saved }; };
(async () => {
  const view = await defined.get("ll-strategy-view-nthome-security").generate({ labels }, hass);
  created.length = 0;
  const card = new (defined.get("nthome-latest-alerts"))();
  card.setConfig({ entities: Object.keys(hass.states).filter((id) => id.startsWith("image.")), empty_text: "none" });
  const shown = [];
  for (const states of [{}, ...(updates ?? [])]) {
    card.hass = { ...hass, states: { ...hass.states, ...states } };
    shown.push({ builds: created.length, config: card.child.config });
  }
  let refused = false;
  try { card.setConfig({}); } catch { refused = true; }
  console.log(JSON.stringify({ view, received, shown, refused, grid: card.getGridOptions() }));
})();
"""


def _home(*entities: dict[str, Any], components: tuple[str, ...] = ("logbook",), **registries: Any) -> dict[str, Any]:
    """Build the part of the ``hass`` object that the script reads."""
    return {
        "states": {
            item["id"]: {
                "entity_id": item["id"],
                "state": item.get("state", "on"),
                "attributes": {"device_class": item.get("device_class"), "friendly_name": item["id"]},
            }
            for item in entities
        },
        "entities": {
            item["id"]: {"labels": [], **{k: v for k, v in item.items() if k not in {"id", "state", "device_class"}}}
            for item in entities
            if item.get("registered", True)
        },
        "devices": registries.get("devices", {}),
        "areas": registries.get("areas", {}),
        "config": {"components": list(components)},
    }


def _run(
    hass: dict[str, Any],
    *,
    labels: tuple[str, ...] = (),
    native: dict[str, Any] | None = None,
    saved: Any = None,
    updates: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Generate the view and drive the alerts card through the given state updates."""
    assert NODE is not None
    payload = {"hass": hass, "labels": labels, "native": native, "saved": saved, "updates": updates}
    result = subprocess.run(  # noqa: S603 - fixed local script, no shell and no user input
        [NODE, "-e", HARNESS, str(SCRIPT), json.dumps(payload)], capture_output=True, check=True, text=True, timeout=30
    )
    parsed: dict[str, Any] = json.loads(result.stdout)
    return parsed


def _sections(result: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    return {item["cards"][0]["heading"]: item["cards"][1:] for item in result["view"]["sections"]}


def _entities(cards: list[dict[str, Any]]) -> list[str]:
    return [card["entity"] for card in cards]


def _alerts(shown: dict[str, Any]) -> list[str]:
    return [stack["cards"][0]["entity"] for stack in shown["config"]["cards"]]


def _activity(result: dict[str, Any]) -> list[str]:
    cards = [card for item in result["view"]["sidebar"]["sections"] for card in item["cards"]]
    (logbook,) = [card for card in cards if card["type"] == "logbook"]
    ids: list[str] = logbook["target"]["entity_id"]
    return ids


NATIVE = {
    "type": "sections",
    "max_columns": 3,
    "sections": [
        {"type": "grid", "cards": [{"type": "heading", "heading": "Hall"}, {"type": "tile", "entity": "lock.door"}]}
    ],
    "sidebar": {
        "sidebar_label": "native",
        "sections": [
            {"cards": [{"type": "alert", "entity": "lock.door"}]},
            {"cards": [{"type": "logbook", "target": {"entity_id": ["lock.door", "person.anna"]}}]},
        ],
    },
}


def test_native_view_is_kept_and_extended() -> None:
    result = _run(
        _home(
            {"id": "lock.door"},
            {"id": "camera.gate"},
            {"id": "binary_sensor.hall", "device_class": "motion"},
        ),
        native=NATIVE,
        saved={"favorite_entities": ["lock.door"], "alert_entities": [{"entity": "lock.door"}]},
    )
    assert list(_sections(result)) == ["cameras", "Hall", "other_sensors"]
    assert result["view"]["sections"][1] == NATIVE["sections"][0]
    assert result["view"]["sidebar"]["sections"][0] == NATIVE["sidebar"]["sections"][0]
    assert _activity(result) == ["lock.door", "person.anna", "binary_sensor.hall"]
    assert result["received"] == [
        {"type": "security", "favorite_entities": ["lock.door"], "alert_entities": [{"entity": "lock.door"}]}
    ]


@pytest.mark.parametrize(
    ("entity", "found"),
    [
        ({"id": "binary_sensor.a", "device_class": "motion"}, True),
        ({"id": "binary_sensor.a", "device_class": "occupancy"}, True),
        ({"id": "binary_sensor.a", "device_class": "vibration"}, True),
        ({"id": "event.a", "device_class": "doorbell"}, True),
        ({"id": "siren.a"}, True),
        ({"id": "siren.a", "registered": False}, True),
        ({"id": "binary_sensor.a", "device_class": "motion", "hidden": True}, False),
        ({"id": "binary_sensor.a", "device_class": "motion", "entity_category": "diagnostic"}, False),
        ({"id": "binary_sensor.a", "device_class": "battery"}, False),
        ({"id": "event.a", "device_class": "button"}, False),
        ({"id": "light.a"}, False),
        ({"id": "constructor.a"}, False),
    ],
)
def test_native_device_classes_decide_what_is_security_related(entity: dict[str, Any], found: bool) -> None:
    sections = _sections(_run(_home(entity), native=NATIVE))
    assert _entities(sections.get("other_sensors", [])) == ([entity["id"]] if found else [])


def test_entity_shown_by_the_native_view_is_not_repeated() -> None:
    result = _run(_home({"id": "lock.door", "labels": ["cctv"]}), labels=("cctv",), native=NATIVE)
    assert list(_sections(result)) == ["Hall"]


def test_cameras_leave_the_native_areas_for_their_own_section() -> None:
    """Regression: each camera was shown twice, and an area with nothing but a camera would keep an empty heading."""

    def heading(text: str) -> dict[str, Any]:
        return {"type": "heading", "heading": text}

    camera = {"type": "picture-entity", "entity": "camera.gate"}
    lock = {"type": "tile", "entity": "lock.door"}
    native = {
        "sections": [
            {"cards": [heading("Favourites"), camera, lock]},
            {"cards": [heading("Ground"), heading("Yard"), camera, heading("Hall"), lock, heading("Attic"), camera]},
            {"cards": [heading("Cellar"), camera]},
        ]
    }
    result = _run(_home({"id": "camera.gate"}, {"id": "lock.door"}), native=native)
    assert _sections(result) == {
        "cameras": [_sections(result)["cameras"][0]],
        "Favourites": [lock],
        "Ground": [heading("Hall"), lock],
    }
    assert sorted(_activity(result)) == ["camera.gate", "lock.door"]


def test_labels_are_found_on_entities_devices_and_areas() -> None:
    hass = _home(
        {"id": "sensor.by_entity", "labels": ["cctv"], "entity_category": "diagnostic"},
        {"id": "sensor.by_device", "device_id": "d1"},
        {"id": "sensor.by_area", "area_id": "a1"},
        {"id": "sensor.by_device_area", "device_id": "d2"},
        {"id": "sensor.device_diagnostic", "device_id": "d1", "entity_category": "diagnostic"},
        {"id": "sensor.other_label", "labels": ["kitchen"]},
        devices={"d1": {"labels": ["cctv"]}, "d2": {"labels": [], "area_id": "a1"}},
        areas={"a1": {"labels": ["cctv"]}},
    )
    sections = _sections(_run(hass, labels=("cctv",), native=NATIVE))
    assert _entities(sections["other_sensors"]) == [
        "sensor.by_area",
        "sensor.by_device",
        "sensor.by_device_area",
        "sensor.by_entity",
    ]
    assert "other_sensors" not in _sections(_run(hass, native=NATIVE))


def test_alert_images_come_from_camera_devices_or_labels() -> None:
    """The images of a router (a Wi-Fi code) or of a vacuum (a map) are not alerts."""
    hass = _home(
        {"id": "image.with_motion", "device_id": "cam1"},
        {"id": "binary_sensor.cam1", "device_class": "motion", "device_id": "cam1"},
        {"id": "image.with_camera", "device_id": "cam2"},
        {"id": "camera.cam2", "device_id": "cam2"},
        {"id": "image.labelled", "labels": ["cctv"]},
        {"id": "image.wifi_code", "device_id": "router"},
        {"id": "image.no_device", "device_id": None},
        {"id": "binary_sensor.no_device", "device_class": "motion", "device_id": None},
    )
    sections = _sections(_run(hass, labels=("cctv",), native=NATIVE))
    (card,) = sections["latest_alerts"]
    assert card["type"] == "custom:nthome-latest-alerts"
    assert card["entities"] == ["image.labelled", "image.with_camera", "image.with_motion"]


def test_alerts_card_shows_the_newest_first_and_rebuilds_only_on_a_new_order() -> None:
    states = {f"image.cam{n}": f"2026-12-25T0{n}:00:00+00:00" for n in range(1, 8)}
    states["image.never"] = "unknown"

    def update(entity: str, state: str) -> dict[str, Any]:
        return {entity: {"entity_id": entity, "state": state, "attributes": {}}}

    result = _run(
        _home(*({"id": entity, "state": state} for entity, state in states.items())),
        native=NATIVE,
        updates=[update("image.cam7", "2026-12-25T08:00:00+00:00"), update("image.cam1", "2026-12-25T09:00:00+00:00")],
    )
    first, same_order, new_order = result["shown"]
    assert _alerts(first) == [f"image.cam{n}" for n in range(7, 1, -1)]
    assert [card["type"] for card in first["config"]["cards"][0]["cards"]] == ["picture-entity", "tile"]
    assert same_order["builds"] == first["builds"] == 1
    assert _alerts(new_order)[:2] == ["image.cam1", "image.cam7"]
    assert result["refused"] is True
    assert result["grid"] == {"columns": "full"}


def test_alerts_card_says_when_there_is_no_image_yet() -> None:
    result = _run(_home({"id": "image.cam", "state": "unavailable"}), native=NATIVE)
    assert result["shown"][0]["config"] == {"type": "markdown", "content": "none", "text_only": True}


def test_activity_is_added_when_the_native_view_has_none() -> None:
    result = _run(_home({"id": "siren.a"}, {"id": "camera.a"}), native={"sections": []})
    assert _activity(result) == ["camera.a", "siren.a"]
    assert result["view"]["type"] == "sections"


def test_activity_needs_the_logbook_integration() -> None:
    assert "sidebar" not in _run(_home({"id": "siren.a"}, components=()), native={"sections": []})["view"]


def test_additions_stay_when_the_native_strategy_is_gone() -> None:
    """A Home Assistant update that moves its strategy must not leave an empty page."""
    result = _run(_home({"id": "camera.gate"}, {"id": "siren.a"}))
    assert list(_sections(result)) == ["cameras", "other_sensors"]
    assert _activity(result) == ["camera.gate", "siren.a"]


def test_unreadable_native_settings_do_not_stop_the_view() -> None:
    result = _run(_home({"id": "camera.gate"}), native=NATIVE, saved="denied")
    assert result["received"] == [{"type": "security"}]
    assert "cameras" in _sections(result)


def test_empty_home_shows_the_native_view() -> None:
    assert list(_sections(_run(_home(), native=NATIVE))) == ["Hall"]
