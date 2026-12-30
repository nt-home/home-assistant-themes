"""Use cases: list, show and hide the packaged dashboards."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Iterable
from typing import Any

from ..domain.errors import DashboardPublishError
from ..domain.models import Dashboard
from ..domain.ports import DashboardCatalog, DashboardPublisher

__all__ = ["DashboardManager"]


class DashboardManager:
    """Coordinate the dashboard catalog and the Home Assistant dashboards."""

    def __init__(
        self,
        catalog: DashboardCatalog,
        publisher: DashboardPublisher,
        run_blocking: Callable[..., Awaitable[Any]],
    ) -> None:
        """Create the manager.

        Args:
            catalog: Source of the packaged dashboards.
            publisher: Home Assistant dashboard operations.
            run_blocking: Coroutine function running a blocking callable off the event loop.
        """
        self._catalog = catalog
        self._publisher = publisher
        self._run_blocking = run_blocking
        self._dashboards: dict[str, Dashboard] = {}

    @property
    def dashboards(self) -> tuple[Dashboard, ...]:
        """Return the dashboards offered, ordered by id."""
        return tuple(self._dashboards.values())

    @property
    def published(self) -> tuple[Dashboard, ...]:
        """Return the dashboards that are currently shown."""
        return tuple(dashboard for dashboard in self.dashboards if self._publisher.is_published(dashboard))

    async def async_load(self) -> tuple[Dashboard, ...]:
        """Read and validate the packaged dashboards without publishing any.

        Returns:
            The dashboards offered.
        """
        loaded: tuple[Dashboard, ...] = await self._run_blocking(self._catalog.list_dashboards)
        self._dashboards = {dashboard.dashboard_id: dashboard for dashboard in loaded}
        return loaded

    def is_published(self, dashboard_id: str) -> bool:
        """Return whether a dashboard is currently shown."""
        dashboard = self._dashboards.get(dashboard_id)
        return dashboard is not None and self._publisher.is_published(dashboard)

    def show(self, dashboard_id: str) -> None:
        """Show a dashboard; one that is already shown stays as it is.

        Args:
            dashboard_id: Id of an offered dashboard.

        Raises:
            DashboardPublishError: The dashboard is not offered or its address is already used.
        """
        dashboard = self._dashboards.get(dashboard_id)
        if dashboard is None:
            raise DashboardPublishError("dashboard is not provided by this integration")
        if not self._publisher.is_published(dashboard):
            self._publisher.publish(dashboard)

    def hide(self, dashboard_id: str) -> None:
        """Hide a dashboard; one that is not shown stays as it is."""
        if dashboard := self._dashboards.get(dashboard_id):
            self._publisher.withdraw(dashboard)

    def show_enabled(self, enabled: Iterable[str]) -> tuple[Dashboard, ...]:
        """Show the enabled dashboards and report those that could not be shown.

        Args:
            enabled: Stored ids; an id that is no longer shipped is ignored.

        Returns:
            The enabled dashboards whose address is already used.
        """
        wanted = set(enabled)
        failed: list[Dashboard] = []
        for dashboard in self.dashboards:
            if dashboard.dashboard_id not in wanted:
                continue
            try:
                self.show(dashboard.dashboard_id)
            except DashboardPublishError:
                failed.append(dashboard)
        return tuple(failed)

    def hide_all(self) -> None:
        """Hide every dashboard this integration shows."""
        for dashboard in self.dashboards:
            self._publisher.withdraw(dashboard)

    def url_path(self, dashboard: Dashboard) -> str:
        """Return the address of a dashboard."""
        return self._publisher.url_path(dashboard)
