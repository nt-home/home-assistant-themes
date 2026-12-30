"""Automation triggers for theme and dashboard changes."""

from __future__ import annotations

from typing import Any, ClassVar, override

import probatio
from homeassistant.const import CONF_OPTIONS
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.trigger import (
    Trigger,
    TriggerActionRunner,
    TriggerConfig,
    TriggerNotTriggeredReporter,
)
from homeassistant.helpers.typing import ConfigType

from .const import (
    ATTR_DASHBOARD,
    ATTR_THEME,
    ATTR_TYPE,
    EVENT_INTERFACE_CHANGED,
    TYPE_DASHBOARD_DISABLED,
    TYPE_DASHBOARD_ENABLED,
    TYPE_THEME_CHANGED,
)


class _InterfaceChangeTrigger(Trigger):
    """Run when the integration reports one kind of change, optionally for chosen values only."""

    _change_type: ClassVar[str]
    _filter_key: ClassVar[str]
    _description: ClassVar[str]

    @override
    @classmethod
    async def async_validate_config(cls, hass: HomeAssistant, config: ConfigType) -> ConfigType:
        """Validate the options of the trigger."""
        schema = probatio.Schema(
            {
                probatio.Optional(CONF_OPTIONS, default=dict): {
                    probatio.Optional(cls._filter_key): probatio.All(cv.ensure_list, [cv.string])
                }
            }
        )
        validated: ConfigType = schema(config)
        return validated

    def __init__(self, hass: HomeAssistant, config: TriggerConfig) -> None:
        """Create the trigger.

        Args:
            hass: The Home Assistant instance.
            config: The validated trigger configuration.
        """
        super().__init__(hass, config)
        self._wanted = frozenset((config.options or {}).get(self._filter_key, ()))

    @override
    async def async_attach_runner(
        self, run_action: TriggerActionRunner, did_not_trigger: TriggerNotTriggeredReporter | None = None
    ) -> CALLBACK_TYPE:
        """Listen for the integration event until the returned function is called."""

        @callback
        def handle_event(event: Event[Any]) -> None:
            """Run the action when the change matches."""
            if event.data.get(ATTR_TYPE) != self._change_type:
                return
            if self._wanted and event.data.get(self._filter_key) not in self._wanted:
                return
            variables = {key: value for key, value in event.data.items() if key != ATTR_TYPE}
            run_action(variables, self._description, event.context)

        return self._hass.bus.async_listen(EVENT_INTERFACE_CHANGED, handle_event)


class ThemeChangedTrigger(_InterfaceChangeTrigger):
    """Run when the theme changed."""

    _change_type = TYPE_THEME_CHANGED
    _filter_key = ATTR_THEME
    _description = "theme changed"


class DashboardEnabledTrigger(_InterfaceChangeTrigger):
    """Run when a dashboard was switched on."""

    _change_type = TYPE_DASHBOARD_ENABLED
    _filter_key = ATTR_DASHBOARD
    _description = "dashboard enabled"


class DashboardDisabledTrigger(_InterfaceChangeTrigger):
    """Run when a dashboard was switched off."""

    _change_type = TYPE_DASHBOARD_DISABLED
    _filter_key = ATTR_DASHBOARD
    _description = "dashboard disabled"


TRIGGERS: dict[str, type[Trigger]] = {
    TYPE_THEME_CHANGED: ThemeChangedTrigger,
    TYPE_DASHBOARD_ENABLED: DashboardEnabledTrigger,
    TYPE_DASHBOARD_DISABLED: DashboardDisabledTrigger,
}


async def async_get_triggers(hass: HomeAssistant) -> dict[str, type[Trigger]]:
    """Return the triggers of the integration.

    Args:
        hass: The Home Assistant instance.

    Returns:
        The trigger classes by key.
    """
    return TRIGGERS
