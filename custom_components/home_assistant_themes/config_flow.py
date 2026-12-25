"""Config, reconfigure and options flows: choose the theme and the optional dashboards."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers.selector import (
    BooleanSelector,
    LabelSelector,
    LabelSelectorConfig,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .application.factory import create_manager
from .const import (
    CONF_SECURITY_DASHBOARD,
    CONF_SECURITY_LABELS,
    CONF_THEME,
    DOMAIN,
    SECTION_DASHBOARDS,
    THEME_DEFAULT,
)
from .domain.errors import ThemeValidationError

__all__ = ["ThemesConfigFlow", "ThemesOptionsFlow"]

ABORT_INVALID_PACK = "invalid_theme_pack"


async def _async_choices(flow_hass: HomeAssistant) -> tuple[str, ...]:
    """Load and validate the packaged themes and return the selectable values.

    Raises:
        ThemeValidationError: A packaged theme file is invalid.
    """
    manager = create_manager(flow_hass)
    await manager.async_load()
    return manager.choices


def _schema(choices: tuple[str, ...], current: str) -> probatio.Schema:
    """Build the theme selection form, preselecting the standard theme if the current one is no longer shipped."""
    default = current if current in choices else THEME_DEFAULT
    selector = SelectSelector(
        SelectSelectorConfig(options=list(choices), mode=SelectSelectorMode.DROPDOWN, translation_key=CONF_THEME)
    )
    return probatio.Schema({probatio.Required(CONF_THEME, default=default): selector})


def _dashboards_section(options: Mapping[str, Any]) -> section:
    """Build the form section that switches the optional dashboards on or off."""
    return section(
        probatio.Schema(
            {
                probatio.Required(
                    CONF_SECURITY_DASHBOARD, default=options.get(CONF_SECURITY_DASHBOARD, False)
                ): BooleanSelector(),
                # Suggested, not a default: a default would bring back labels that the user just removed.
                probatio.Optional(
                    CONF_SECURITY_LABELS, description={"suggested_value": options.get(CONF_SECURITY_LABELS, [])}
                ): LabelSelector(LabelSelectorConfig(multiple=True)),
            }
        ),
        {"collapsed": False},
    )


def _flatten_options(user_input: Mapping[str, Any]) -> dict[str, Any]:
    """Merge the dashboards section into the flat options that the setup code reads."""
    dashboards = user_input[SECTION_DASHBOARDS]
    return {
        CONF_THEME: user_input[CONF_THEME],
        CONF_SECURITY_DASHBOARD: dashboards[CONF_SECURITY_DASHBOARD],
        CONF_SECURITY_LABELS: dashboards.get(CONF_SECURITY_LABELS, []),
    }


class ThemesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the integration by choosing the first theme."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(self, user_input: Mapping[str, Any] | None = None) -> ConfigFlowResult:
        """Show the theme choice and create the entry.

        Args:
            user_input: The submitted form, or None on the first call.

        Returns:
            The next flow result.
        """
        try:
            choices = await _async_choices(self.hass)
        except ThemeValidationError:
            return self.async_abort(reason=ABORT_INVALID_PACK)
        if user_input is not None:
            return self.async_create_entry(
                title="Home Assistant Themes", data={}, options={CONF_THEME: user_input[CONF_THEME]}
            )
        return self.async_show_form(step_id="user", data_schema=_schema(choices, THEME_DEFAULT))

    async def async_step_reconfigure(self, user_input: Mapping[str, Any] | None = None) -> ConfigFlowResult:
        """Change the selected theme of the existing entry.

        Args:
            user_input: The submitted form, or None on the first call.

        Returns:
            The next flow result.
        """
        entry = self._get_reconfigure_entry()
        try:
            choices = await _async_choices(self.hass)
        except ThemeValidationError:
            return self.async_abort(reason=ABORT_INVALID_PACK)
        if user_input is not None:
            return self.async_update_reload_and_abort(
                entry, options={**entry.options, CONF_THEME: user_input[CONF_THEME]}
            )
        return self.async_show_form(
            step_id="reconfigure", data_schema=_schema(choices, entry.options.get(CONF_THEME, THEME_DEFAULT))
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> ThemesOptionsFlow:
        """Return the options flow.

        Args:
            config_entry: The entry being configured.

        Returns:
            The options flow.
        """
        return ThemesOptionsFlow()


class ThemesOptionsFlow(OptionsFlowWithReload):
    """Choose the theme and the optional dashboards; the entry reloads to apply them."""

    async def async_step_init(self, user_input: Mapping[str, Any] | None = None) -> ConfigFlowResult:
        """Show the options and save them.

        Args:
            user_input: The submitted form, or None on the first call.

        Returns:
            The next flow result.
        """
        try:
            choices = await _async_choices(self.hass)
        except ThemeValidationError:
            return self.async_abort(reason=ABORT_INVALID_PACK)
        if user_input is not None:
            return self.async_create_entry(data={**self.config_entry.options, **_flatten_options(user_input)})
        options = self.config_entry.options
        schema = _schema(choices, options.get(CONF_THEME, THEME_DEFAULT)).extend(
            {probatio.Required(SECTION_DASHBOARDS): _dashboards_section(options)}
        )
        return self.async_show_form(step_id="init", data_schema=schema)
