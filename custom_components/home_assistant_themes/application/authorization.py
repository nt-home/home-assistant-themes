"""Administrator check for state-changing entities (SR-017, SR-018)."""

from __future__ import annotations

import logging

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import Unauthorized

__all__ = ["async_require_admin"]

_LOGGER = logging.getLogger(__name__)


async def async_require_admin(hass: HomeAssistant, context: Context | None, subject: str) -> None:
    """Refuse a call made by a non-administrator user and audit the refusal.

    Calls without a user (automations, system) are allowed, as for admin services.

    Args:
        hass: The Home Assistant instance.
        context: Context of the call.
        subject: What the call changes, named in the audit record.

    Raises:
        Unauthorized: The calling user is not an administrator.
    """
    if context is None or context.user_id is None:
        return
    user = await hass.auth.async_get_user(context.user_id)
    if user is not None and user.is_admin:
        return
    _LOGGER.warning("Audit: %s change refused for a non-administrator user", subject)
    raise Unauthorized(context=context)
