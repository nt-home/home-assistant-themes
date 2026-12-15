"""Packaged catalog and directory store tests."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from custom_components.home_assistant_themes.const import PACKAGED_THEMES_DIR_NAME
from custom_components.home_assistant_themes.domain.errors import ThemeStorageError, ThemeValidationError
from custom_components.home_assistant_themes.domain.models import ThemePack
from custom_components.home_assistant_themes.infrastructure.catalog import PackagedThemeCatalog
from custom_components.home_assistant_themes.infrastructure.store import DirectoryThemeStore

PACKAGED = (
    Path(__file__).resolve().parent.parent / "custom_components" / "home_assistant_themes" / PACKAGED_THEMES_DIR_NAME
)
MINIMAL = """\
Mini Theme:
  primary-color: "#112233"
  modes:
    light:
      app-theme-color: "#FFFFFF"
    dark:
      app-theme-color: "#000000"
"""


def test_packaged_catalog_loads_every_pack() -> None:
    packs = PackagedThemeCatalog(PACKAGED).list_packs()
    assert [pack.pack_id for pack in packs] == ["liquid_glass"]
    assert packs[0].theme_names == ("NTHome Liquid Glass", "NTHome Liquid Glass Contrast")
    assert packs[0].title == "Liquid Glass"


def test_hidden_files_are_ignored(tmp_path: Path) -> None:
    (tmp_path / "real_pack.yaml").write_text(MINIMAL, encoding="utf-8")
    (tmp_path / "._real_pack.yaml").write_bytes(b"\x00\x05binary")
    assert [pack.pack_id for pack in PackagedThemeCatalog(tmp_path).list_packs()] == ["real_pack"]


def test_store_ignores_hidden_files(tmp_path: Path) -> None:
    root = tmp_path / "owned"
    root.mkdir()
    (root / ".hidden.yaml").write_text("keep", encoding="utf-8")
    store = DirectoryThemeStore(root)
    store.install((_pack("one"),))
    store.remove_all()
    assert (root / ".hidden.yaml").exists()


def test_new_pack_file_is_discovered(tmp_path: Path) -> None:
    (tmp_path / "second_pack.yaml").write_text(MINIMAL, encoding="utf-8")
    (tmp_path / "first_pack.yaml").write_text(MINIMAL.replace("Mini", "Other"), encoding="utf-8")
    packs = PackagedThemeCatalog(tmp_path).list_packs()
    assert [pack.pack_id for pack in packs] == ["first_pack", "second_pack"]


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("Bad Name.yaml", MINIMAL),
        ("pack.yaml", "key: [unclosed"),
        ("pack.yaml", "just a string"),
        ("pack.yaml", MINIMAL.replace('"#000000"', '"url(https://example.invalid/a.png)"')),
    ],
)
def test_invalid_pack_is_rejected(tmp_path: Path, name: str, content: str) -> None:
    (tmp_path / name).write_text(content, encoding="utf-8")
    with pytest.raises(ThemeValidationError):
        PackagedThemeCatalog(tmp_path).list_packs()


def test_oversized_pack_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "big.yaml").write_text(MINIMAL + "# " + "x" * (256 * 1024), encoding="utf-8")
    with pytest.raises(ThemeValidationError, match="PF-001"):
        PackagedThemeCatalog(tmp_path).list_packs()


def test_non_utf8_pack_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "pack.yaml").write_bytes(b"\xff\xfe\x00bad")
    with pytest.raises(ThemeValidationError, match="TH-001"):
        PackagedThemeCatalog(tmp_path).list_packs()


def _pack(pack_id: str) -> ThemePack:
    return ThemePack(pack_id=pack_id, theme_names=("Mini Theme",), text=MINIMAL)


def test_store_installs_and_removes_stale_files(tmp_path: Path) -> None:
    root = tmp_path / "themes" / "home_assistant_themes"
    store = DirectoryThemeStore(root)
    store.install((_pack("one"), _pack("two")))
    assert sorted(path.name for path in root.iterdir()) == ["one.yaml", "two.yaml"]
    assert (root / "one.yaml").read_text(encoding="utf-8") == MINIMAL
    store.install((_pack("one"),))
    assert [path.name for path in root.iterdir()] == ["one.yaml"]


def test_store_leaves_foreign_files_alone(tmp_path: Path) -> None:
    root = tmp_path / "owned"
    root.mkdir()
    (root / "notes.txt").write_text("keep", encoding="utf-8")
    store = DirectoryThemeStore(root)
    store.install((_pack("one"),))
    store.remove_all()
    assert (root / "notes.txt").exists()
    assert not (root / "one.yaml").exists()


def test_store_remove_all_deletes_empty_folder(tmp_path: Path) -> None:
    root = tmp_path / "owned"
    store = DirectoryThemeStore(root)
    store.install((_pack("one"),))
    store.remove_all()
    assert not root.exists()
    store.remove_all()


def test_store_rejects_escaping_pack_id(tmp_path: Path) -> None:
    store = DirectoryThemeStore(tmp_path / "owned")
    with pytest.raises(ThemeValidationError, match="TH-019"):
        store.install((_pack("../escape"),))
    assert not (tmp_path / "escape.yaml").exists()


def test_store_rejects_symlink_escape(tmp_path: Path) -> None:
    root = tmp_path / "owned"
    root.mkdir()
    outside = tmp_path / "outside.yaml"
    outside.write_text("untouched", encoding="utf-8")
    (root / "one.yaml").symlink_to(outside)
    with pytest.raises(ThemeStorageError):
        DirectoryThemeStore(root).install((_pack("one"),))
    assert outside.read_text(encoding="utf-8") == "untouched"


def test_store_install_failure_is_translated(tmp_path: Path) -> None:
    root = tmp_path / "owned"
    with (
        patch("pathlib.Path.mkdir", side_effect=PermissionError),
        pytest.raises(ThemeStorageError),
    ):
        DirectoryThemeStore(root).install((_pack("one"),))


def test_store_remove_failure_is_translated(tmp_path: Path) -> None:
    root = tmp_path / "owned"
    store = DirectoryThemeStore(root)
    store.install((_pack("one"),))
    with (
        patch("pathlib.Path.unlink", side_effect=PermissionError),
        pytest.raises(ThemeStorageError),
    ):
        store.remove_all()
