"""Layer import rules (layer.architecture.requirements): imports point inward only."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "custom_components" / "home_assistant_themes"
PRESENTATION = {"config_flow", "select", "switch", "diagnostics", "logbook", "trigger"}
FORBIDDEN_THIRD_PARTY = {
    "domain": {"homeassistant", "yaml", "probatio", "voluptuous"},
    "infrastructure": {"probatio", "voluptuous"},
    "application": {"yaml"},
}
FORBIDDEN_SIBLINGS = {
    "domain": {"application", "infrastructure", "const", *PRESENTATION},
    "infrastructure": {"application", *PRESENTATION},
    "application": PRESENTATION,
}


def _sources(folder: Path) -> list[Path]:
    """Return the Python files of a folder, ignoring macOS ``._`` resource-fork files."""
    return sorted(path for path in folder.glob("*.py") if not path.name.startswith("._"))


FILES = [(layer, path) for layer in FORBIDDEN_SIBLINGS for path in _sources(ROOT / layer)]


def _imports(path: Path) -> set[str]:
    """Return top-level targets of every import in the file."""
    targets: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            targets.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level == 0:
                targets.add(module.split(".")[0])
            elif node.level == 1:
                targets.add(f"sibling:{module.split('.')[0] or path.stem}")
            else:
                targets.add(module.split(".")[0] if module else "")
    return targets


@pytest.mark.parametrize(("layer", "path"), FILES, ids=[f"{layer}/{path.name}" for layer, path in FILES])
def test_layer_imports_point_inward(layer: str, path: Path) -> None:
    imports = _imports(path)
    assert not imports & FORBIDDEN_THIRD_PARTY[layer], f"{path.name} imports a forbidden package"
    assert not imports & FORBIDDEN_SIBLINGS[layer], f"{path.name} imports an outer layer"


def test_domain_imports_only_stdlib_and_domain() -> None:
    allowed_siblings = {"dashboard_validation", "errors", "limits", "models", "ports", "validation", "__init__"}
    for path in _sources(ROOT / "domain"):
        for target in _imports(path):
            if target.startswith("sibling:"):
                assert target.removeprefix("sibling:") in allowed_siblings or target.removeprefix("sibling:") == "", (
                    path.name
                )
            else:
                assert target in {"", "__future__", *__import__("sys").stdlib_module_names}, f"{path.name}: {target}"


def test_infrastructure_may_not_import_presentation_or_application() -> None:
    for path in _sources(ROOT / "infrastructure"):
        assert not {t for t in _imports(path) if t.removeprefix("sibling:") in PRESENTATION | {"application"}}


def test_only_the_factory_builds_adapters() -> None:
    for path in ROOT.rglob("*.py"):
        if path.name.startswith("._") or path.name == "factory.py" or path.parent.name == "infrastructure":
            continue
        text = path.read_text(encoding="utf-8")
        assert "FrontendAdapter(" not in text
        assert "DirectoryThemeStore(" not in text
        assert "PackagedThemeCatalog(" not in text
        assert "PackagedDashboardCatalog(" not in text
        assert "LovelaceDashboardPublisher(" not in text


def test_presentation_does_not_import_infrastructure() -> None:
    for name in PRESENTATION:
        imports = _imports(ROOT / f"{name}.py")
        assert not any(t.endswith("infrastructure") or t == "sibling:infrastructure" for t in imports)
        assert "infrastructure" not in (ROOT / f"{name}.py").read_text(encoding="utf-8").replace("infrastructure/", "")
