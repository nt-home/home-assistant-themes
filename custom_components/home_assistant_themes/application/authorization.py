"""Administrator check for state-changing entities (SR-017, SR-018)."""

from __future__ import annotations

import logging

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import Unauthorized

__all__ = ["async_require_admin"]

_LOGGER = logging.getLogger(__name__)


async def async_require_admin(hass: HomeAssistant, context: Context | None) -> None:
    """Refuse a call made by a non-administrator user and audit the refusal.

    Calls without a user (automations, system) are allowed, as for admin services.

    Args:
        hass: The Home Assistant instance.
        context: Context of the call.

    Raises:
        Unauthorized: The calling user is not an administrator.
    """
    if context is None or context.user_id is None:
        return
    user = await hass.auth.async_get_user(context.user_id)
    if user is not None and user.is_admin:
        return
    _LOGGER.warning("Audit: theme change refused for a non-administrator user")
    raise Unauthorized(context=context)
