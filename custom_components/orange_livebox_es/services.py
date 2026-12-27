"""Acciones de la integración: clientes del router (spec 004) y sus luces (spec 010)."""

from __future__ import annotations

from homeassistant.components.device_tracker import DOMAIN as DEVICE_TRACKER_DOMAIN
from homeassistant.components.switch import DOMAIN as SWITCH_DOMAIN
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, service
from homeassistant.helpers.entity import Entity
import voluptuous as vol

from .api.schedule import DAYS
from .const import DOMAIN

SERVICE_SET_DEVICE_NAME = "set_device_name"
SERVICE_SET_ACCESS_SCHEDULE = "set_access_schedule"
SERVICE_SET_LED_SCHEDULE = "set_led_schedule"


async def _async_set_led_schedule(entity: Entity, call: ServiceCall) -> None:
    """Solo el switch *LED* admite la acción; los demás de la integración dan un error."""
    handler = getattr(entity, "async_set_led_schedule", None)
    if handler is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_led_switch")
    await handler(**{day: call.data[day] for day in DAYS if day in call.data})


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Registra las acciones sobre los ``device_tracker`` y el switch *LED*."""
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_SET_DEVICE_NAME,
        entity_domain=DEVICE_TRACKER_DOMAIN,
        schema={vol.Required("name"): cv.string},
        func="async_set_router_name",
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_SET_ACCESS_SCHEDULE,
        entity_domain=DEVICE_TRACKER_DOMAIN,
        schema={vol.Optional(day): cv.string for day in DAYS},
        func="async_set_access_schedule",
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        SERVICE_SET_LED_SCHEDULE,
        entity_domain=SWITCH_DOMAIN,
        schema={vol.Optional(day): cv.string for day in DAYS},
        func=_async_set_led_schedule,
    )
