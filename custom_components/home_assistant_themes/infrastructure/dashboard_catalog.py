"""Catalog of the dashboards packaged inside the integration."""

from __future__ import annotations

import logging
from pathlib import Path

from ..domain.dashboard_validation import build_dashboard
from ..domain.errors import ThemeValidationError
from ..domain.models import Dashboard
from .yaml_reader import definition_files, read_definition

__all__ = ["PackagedDashboardCatalog"]

_LOGGER = logging.getLogger(__name__)


class PackagedDashboardCatalog:
    """Read and validate every ``*.yaml`` dashboard in one folder."""

    def __init__(self, directory: Path) -> None:
        """Create the catalog.

        Args:
            directory: Folder holding one definition file per dashboard.
        """
        self._directory = directory

    def list_dashboards(self) -> tuple[Dashboard, ...]:
        """Return every valid dashboard, ordered by id.

        An invalid file is logged and left out, so it affects neither the themes nor the other dashboards.

        Returns:
            The valid dashboards.
        """
        dashboards: list[Dashboard] = []
        for path in definition_files(self._directory):
            try:
                _, document = read_definition(path)
                dashboards.append(build_dashboard(path.stem, document))
            except ThemeValidationError as err:
                _LOGGER.error("Dashboard file is not offered: %s", err)
        return tuple(dashboards)
