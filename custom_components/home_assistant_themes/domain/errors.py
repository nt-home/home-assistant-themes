"""Domain errors for the theme integration."""

from __future__ import annotations


class ThemeError(Exception):
    """Base class of every error raised by the theme integration."""


class ThemeValidationError(ThemeError):
    """A packaged theme or dashboard file broke an authoring or security rule.

    The message names the rule, the file or theme and the key, never an absolute path.
    """

    def __init__(self, rule_id: str, location: str, detail: str) -> None:
        """Build the error.

        Args:
            rule_id: Identifier of the broken rule, for example ``TH-002``.
            location: Pack, theme or dashboard (and key) the rule applies to.
            detail: Short description of the fix.
        """
        super().__init__(f"{rule_id} {location}: {detail}")
        self.rule_id = rule_id
        self.location = location
        self.detail = detail


class ThemeStorageError(ThemeError):
    """The theme directory could not be written or cleaned."""


class ThemeActivationError(ThemeError):
    """The frontend refused to reload or select a theme."""


class ThemeSelectionError(ThemeError):
    """The requested theme is not provided by this integration."""


class DashboardPublishError(ThemeError):
    """The dashboard is not provided by this integration or its address is already used."""
