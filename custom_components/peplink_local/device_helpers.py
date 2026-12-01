"""Helpers for linking Peplink devices to their parent device in the registry."""
from __future__ import annotations

import inspect
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN

# Home Assistant deprecated DeviceInfo(via_device=(domain, identifier)) in favour of
# via_device_id=<registry id> (removed in 2027.8). Older cores only accept via_device,
# so pick whichever the running core supports.
SUPPORTS_VIA_DEVICE_ID: bool = (
    "via_device_id" in inspect.signature(dr.DeviceRegistry.async_get_or_create).parameters
)


def via_kwargs(
    hass: HomeAssistant, config_entry_id: str, parent_identifier: str
) -> dict[str, Any]:
    """Return the DeviceInfo kwargs that link a device to its parent.

    ``parent_identifier`` is the second element of the parent's
    ``(DOMAIN, identifier)`` device identifier. The parent must already be
    registered, by ``config_entry_id``, when the core accepts ``via_device_id``.
    """
    if not SUPPORTS_VIA_DEVICE_ID:
        return {"via_device": (DOMAIN, parent_identifier)}
    # Identifiers are only unique per config entry, so look the parent up within
    # this entry (async_get_device is deprecated for that reason).
    parent = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, parent_identifier), config_entry_id
    )
    if parent is None:
        return {}
    return {"via_device_id": parent.id}


def via_router(coordinator: Any) -> dict[str, Any]:
    """Return the DeviceInfo kwargs that link a device to the router device."""
    entry_id = coordinator.config_entry.entry_id
    return via_kwargs(coordinator.hass, entry_id, entry_id)


def ensure_device(
    hass: HomeAssistant,
    config_entry_id: str,
    identifier: str,
    parent_identifier: str | None = None,
    **fields: Any,
) -> None:
    """Register a device up front so child devices can reference its registry id.

    Entities are added concurrently, so a child device cannot rely on a parent
    device that is only created by one of the parent's own entities.
    """
    kwargs: dict[str, Any] = dict(fields)
    if parent_identifier is not None:
        kwargs.update(via_kwargs(hass, config_entry_id, parent_identifier))
    dr.async_get(hass).async_get_or_create(
        config_entry_id=config_entry_id,
        identifiers={(DOMAIN, identifier)},
        **kwargs,
    )
