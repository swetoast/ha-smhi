"""Diagnostics: the location (rounded away), status and what the last forecast held."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

TO_REDACT = {"latitude", "longitude", "lat", "lon"}


def _summary(value: Any, depth: int = 0) -> Any:
    """Keep the shape without dumping the whole forecast: lists become their length."""
    if isinstance(value, dict) and depth < 3:
        return {k: _summary(v, depth + 1) for k, v in value.items()}
    if isinstance(value, list):
        return f"list[{len(value)}]"
    return value if not isinstance(value, dict) else "dict"


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    coordinator = entry.runtime_data
    return {
        "entry": async_redact_data({**entry.data, **entry.options}, TO_REDACT),
        "last_update_success": coordinator.last_update_success,
        "last_exception": repr(coordinator.last_exception) if coordinator.last_exception else None,
        "data": async_redact_data(_summary(coordinator.data), TO_REDACT) if isinstance(coordinator.data, dict) else repr(type(coordinator.data)),
    }
