"""Objects that live as long as the config entry is loaded."""

from __future__ import annotations

from dataclasses import dataclass

from .dashboards import DashboardManager
from .manager import ThemeManager

__all__ = ["ThemesRuntimeData"]


@dataclass(frozen=True, slots=True)
class ThemesRuntimeData:
    """Runtime data of the config entry.

    Attributes:
        themes: The theme use cases.
        dashboards: The dashboard use cases.
    """

    themes: ThemeManager
    dashboards: DashboardManager
