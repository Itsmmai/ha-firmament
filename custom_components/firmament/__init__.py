"""Firmament: weather and sky effects over your dashboards."""

from pathlib import Path

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, VERSION
from .coordinator import SkyCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = ["binary_sensor", "select", "switch"]
SIGNAL = f"{DOMAIN}_update"
URL = f"/{DOMAIN}/firmament.js"


def _payload(hass: HomeAssistant) -> dict:
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        coordinator: SkyCoordinator = entry.runtime_data
        return {"active": coordinator.shown, "settings": coordinator.cfg, "meteor_rate": coordinator.meteor_rate,
                "wind": coordinator.wind, "boost": coordinator.boost, "phase": coordinator.phase, "zodiac": coordinator.zodiac,
                "eclipse": coordinator.eclipse, "south": hass.config.latitude < 0}
    return {"active": [], "settings": None}


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    @callback
    def push() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], _payload(hass)))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL, push)
    connection.send_result(msg["id"])
    push()


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    await hass.http.async_register_static_paths(
        [StaticPathConfig(URL, str(Path(__file__).parent / "frontend" / "firmament.js"), False)]
    )
    add_extra_js_url(hass, f"{URL}?v={VERSION}")
    websocket_api.async_register_command(hass, ws_subscribe)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = SkyCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    @callback
    def publish() -> None:
        async_dispatcher_send(hass, SIGNAL)

    entry.async_on_unload(coordinator.async_add_listener(publish))
    coordinator.watch()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    # Screens that were already connected get the new settings
    entry.async_on_state_change(publish)
    return True


async def _reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
