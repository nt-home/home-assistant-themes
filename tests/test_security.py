"""Security control tests (marker ``security``): SEC-CHECK greps and hostile inputs."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from custom_components.home_assistant_themes.domain.dashboard_validation import build_dashboard
from custom_components.home_assistant_themes.domain.errors import ThemeValidationError
from custom_components.home_assistant_themes.domain.validation import validate_themes
from custom_components.home_assistant_themes.infrastructure.yaml_reader import read_definition

pytestmark = pytest.mark.security

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "custom_components" / "home_assistant_themes"
SOURCES = [path for path in COMPONENT.rglob("*.py") if not path.name.startswith("._")]
DASHBOARDS = [path for path in (COMPONENT / "dashboards").glob("*.yaml") if not path.name.startswith("._")]
SAMPLE = ROOT / "docs" / "samples" / "dashboard.yaml"
THEMES = [path for path in (COMPONENT / "themes").glob("*.yaml") if not path.name.startswith("._")]


@pytest.mark.parametrize("path", SOURCES, ids=lambda path: str(path.relative_to(COMPONENT)))
def test_source_has_no_open_call_no_url_no_secret_logging(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"\bopen\(", text)
    assert not re.search(r"https?://", text)
    assert not re.search(r"_LOGGER\.(debug|info|warning|error)\(.*(password|secret|token|key)", text)
    assert not re.search(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", text)
    assert not re.search(r"\b(eval|exec|pickle)\(|shell=True|CERT_NONE", text)


def test_yaml_is_only_read_with_safe_load() -> None:
    for path in SOURCES:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"yaml\.(load|unsafe_load|full_load)\(", text)


@pytest.mark.parametrize("path", THEMES, ids=lambda path: path.name)
def test_packaged_themes_have_no_remote_or_executable_content(path: Path) -> None:
    text = path.read_text(encoding="utf-8").lower()
    for fragment in ("http://", "https://", "@import", "javascript:", "extra_module_url", "card-mod", "<script"):
        code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        assert fragment not in code, fragment


def test_exactly_one_integration_and_no_custom_components_init() -> None:
    assert not (ROOT / "custom_components" / "__init__.py").exists()
    folders = [p for p in (ROOT / "custom_components").iterdir() if p.is_dir() and not p.name.startswith(("._", "__"))]
    assert [p.name for p in folders] == ["home_assistant_themes"]


@pytest.mark.parametrize(
    "value",
    [
        "url(//evil.invalid/x)",
        "url('http://evil.invalid/x')",
        "url(javascript:alert(1))",
        "red}body{display:none",
        "x" * 10 + "\r\nbody",
        "@IMPORT url(x)",
        "EXPRESSION(alert(1))",
    ],
)
def test_hostile_values_are_rejected(value: str) -> None:
    theme = {
        "Hostile": {"a-b": value, "modes": {"light": {"app-theme-color": "#fff"}, "dark": {"app-theme-color": "#000"}}}
    }
    with pytest.raises(ThemeValidationError):
        validate_themes(theme, 100)


@pytest.mark.parametrize("path", [SAMPLE, *DASHBOARDS], ids=lambda path: path.name)
def test_shipped_dashboards_and_the_sample_are_valid(path: Path) -> None:
    """The catalog leaves an invalid file out at run time, so the build must fail for it here."""
    _, document = read_definition(path)
    assert build_dashboard(path.stem, document).title


@pytest.mark.parametrize(
    "card",
    [
        {"type": "custom:button-card"},
        {"type": "CUSTOM:button-card"},
        {"type": "grid", "cards": [{"type": "tile", "features": [{"type": "custom:x"}]}]},
        {"type": "iframe", "url": "https://evil.invalid"},
        {"type": "iframe", "url": "//evil.invalid"},
        {"type": "iframe", "url": " \\/evil.invalid"},
        {"type": "iframe", "url": "ht\ntps://evil.invalid"},
        {"type": "iframe", "url": "java\tscript:alert(1)"},
        {"type": "iframe", "url": "data:text/html,x"},
        {"type": "markdown", "content": "![x](HTTPS://evil.invalid/x.png)"},
        {"type": "markdown", "content": "<img src=//evil.invalid/x>"},
        {"type": "markdown", "https://evil.invalid": "key"},
        {"type": "markdown", "content": '<img src="https&#58;//evil.invalid/x">'},
        {"type": "markdown", "content": "<img src='&#47;/evil.invalid/x'>"},
        {"type": "markdown", "content": "![x](<//evil.invalid/x>)"},
        {"type": "markdown", "content": "![x][r]\n\n[r]: //evil.invalid/x"},
        {"type": "iframe", "url": "data: text/html,x"},
        {"type": "iframe", "url": "data:;base64,eA=="},
    ],
)
def test_hostile_dashboard_content_is_refused(card: dict[str, object]) -> None:
    """DSH-R05 and DSH-R06."""
    document = {"title": "X", "icon": "mdi:sofa", "config": {"views": [{"cards": [card]}]}}
    with pytest.raises(ThemeValidationError, match="DSH-R0[56]"):
        build_dashboard("hostile", document)


def test_title_is_checked_for_addresses() -> None:
    """The title is shown in a Repairs issue, which renders Markdown links."""
    document = {"title": "[x](https://evil.invalid)", "icon": "mdi:sofa", "config": {"views": [{}]}}
    with pytest.raises(ThemeValidationError, match="DSH-R06"):
        build_dashboard("hostile", document)


BRIDGE = COMPONENT / "frontend" / "iframe-theme.js"


@pytest.mark.parametrize("script", sorted(BRIDGE.parent.glob("[!.]*.js")), ids=lambda path: path.name)
def test_frontend_scripts_have_no_network_or_dynamic_code(script: Path) -> None:
    text = script.read_text(encoding="utf-8")
    for fragment in (
        "http://", "https://", "fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "eval(", "new Function",
        "innerHTML", "document.write", "postMessage", "import(", "localStorage", "document.cookie",
    ):  # fmt: skip
        assert fragment not in text, fragment


def test_iframe_bridge_copies_colour_tokens_only() -> None:
    text = BRIDGE.read_text(encoding="utf-8")
    assert "COLOUR_VARIABLE.test(name)" in text
    for fragment in (
        "radius",
        "font",
        "box-shadow",
        "spacing",
        "padding",
        "width",
        "height",
        "mdc-shape",
        "accent-color:",
    ):
        assert fragment not in text, fragment
