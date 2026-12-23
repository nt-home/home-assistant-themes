"""The release workflow writes complete release notes."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def test_release_notes_state_the_required_facts(tmp_path: Path) -> None:
    """Run the real workflow step for the current version."""
    workflow = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8"))
    steps = workflow["jobs"]["release"]["steps"]
    script = next(step["run"] for step in steps if step.get("name") == "Extract the release notes")
    manifest = ROOT / "custom_components/home_assistant_themes/manifest.json"
    version = json.loads(manifest.read_text(encoding="utf-8"))["version"]
    for name in ("CHANGELOG.md", "hacs.json"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    (tmp_path / "dist").mkdir()

    subprocess.run(  # noqa: S603 - fixed script from this repository, no user input
        ["/bin/bash", "-e", "-c", script],
        cwd=tmp_path,
        env={**os.environ, "TAG": f"v{version}"},
        check=True,
        timeout=30,
    )

    notes = (tmp_path / "dist/release-notes.md").read_text(encoding="utf-8")
    minimum = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))["homeassistant"]
    assert f"Bumped version to {version}" in notes
    assert f"**Minimum Home Assistant version:** {minimum}" in notes
    assert "**Support period:**" in notes
    assert "**Removal:**" in notes
    assert "\n## [" not in notes
