"""Immutable domain models."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ThemePack:
    """One validated theme file shipped with the integration.

    Attributes:
        pack_id: File stem of the pack, lowercase snake case.
        theme_names: Names of the themes the file defines, in file order.
        text: Validated UTF-8 text of the file, copied unchanged to the themes folder.
    """

    pack_id: str
    theme_names: tuple[str, ...]
    text: str

    @property
    def title(self) -> str:
        """Return a human readable title derived from the pack id."""
        return self.pack_id.replace("_", " ").title()


@dataclass(frozen=True, slots=True)
class Dashboard:
    """One validated dashboard shipped with the integration.

    Attributes:
        dashboard_id: File stem of the definition, lowercase snake case.
        title: Name shown in the sidebar and in the settings.
        icon: Material Design icon, for example ``mdi:sofa``.
        config: Home Assistant dashboard configuration, never changed after loading.
        require_admin: Hide the dashboard from users who are not administrators.
        show_in_sidebar: List the dashboard in the sidebar.
    """

    dashboard_id: str
    title: str
    icon: str
    config: Mapping[str, Any]
    require_admin: bool = False
    show_in_sidebar: bool = True


@dataclass(frozen=True, slots=True)
class InterfaceState:
    """What the integration currently shows, compared to find out what changed.

    Attributes:
        theme: The theme in use.
        dashboards: The dashboards that are published.
    """

    theme: str
    dashboards: tuple[Dashboard, ...] = ()
