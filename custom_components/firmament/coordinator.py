"""Keeps the list of active effects up to date."""

from datetime import timedelta
import logging
import math

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .astro import eclipse, elongation
from .const import DEFAULTS, DOMAIN, KINDS, WEATHER_KINDS
from . import showers as download
from .logic import (
    SHOWERS, shower_dates,
    active_effects, calendar_effects, zodiac, height_factor, near_shower, quiet, wind_kmh, wind_push,
)

_LOGGER = logging.getLogger(__name__)


def settings(entry: ConfigEntry) -> dict:
    return {key: {**value, **entry.options.get(key, {})} for key, value in DEFAULTS.items()}


class SkyCoordinator(DataUpdateCoordinator[set[str]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(minutes=1),
            request_refresh_debouncer=Debouncer(hass, _LOGGER, cooldown=2, immediate=True),
        )
        self.cfg = settings(entry)
        self.weather: str = entry.data["weather_entity"]
        self.enabled = True
        self.demo = "off"
        self._since: dict = {}
        self.meteor_rate: float | None = None
        self._found: list = []
        self._fetch_after = None
        self.wind = 0.0
        self.phase = 180.0
        self.zodiac = zodiac(dt_util.now().date())
        self.eclipse: dict | None = None
        self.boost: dict[str, float] = {}

    @callback
    def watch(self) -> None:
        entities = [self.weather, self.cfg["general"]["sun_entity"]]
        entities += [self.cfg[k]["entity"] for k in KINDS if self.cfg[k].get("entity")]
        if self.cfg["meteors"].get("rate_entity"):
            entities.append(self.cfg["meteors"]["rate_entity"])

        entities += [self.cfg[k]["weather_entity"] for k in WEATHER_KINDS if self.cfg[k].get("weather_entity")]

        entities += self.cfg["balloons"].get("calendars", [])

        async def changed(_event) -> None:
            await self.async_request_refresh()

        self.config_entry.async_on_unload(async_track_state_change_event(self.hass, entities, changed))

    async def _today(self, now, weather: str) -> str | None:
        try:
            response = await self.hass.services.async_call(
                "weather", "get_forecasts", {"entity_id": weather, "type": "daily"},
                blocking=True, return_response=True,
            )
        except HomeAssistantError as err:
            _LOGGER.debug("No daily forecast for %s: %s", weather, err)
            return None
        for item in (response or {}).get(weather, {}).get("forecast", []):
            when = dt_util.parse_datetime(item["datetime"])
            if when and dt_util.as_local(when).date() == now.date():
                return item.get("condition")
        return None

    def _wind(self) -> tuple[float, float]:
        """Wind speed (km/h) and horizontal push from the weather entity used for wind."""
        found = self.hass.states.get(self.cfg["wind"].get("weather_entity") or self.weather)
        if not found:
            return 0, 0
        kmh = wind_kmh(found.attributes.get("wind_speed"), found.attributes.get("wind_speed_unit"))
        return kmh, wind_push(kmh, found.attributes.get("wind_bearing"))

    async def _events(self) -> set[str]:
        summaries = []
        # One call per calendar, so a broken one does not hide the others
        for calendar in self.cfg["balloons"].get("calendars", []):
            try:
                response = await self.hass.services.async_call(
                    "calendar", "get_events", {"entity_id": calendar, "duration": {"minutes": 1}},
                    blocking=True, return_response=True,
                )
            except HomeAssistantError as err:
                _LOGGER.debug("No events for %s: %s", calendar, err)
                continue
            events = (response or {}).get(calendar, {}).get("events", [])
            summaries += [event.get("summary") or "" for event in events]
        return calendar_effects(summaries)

    async def _fetch_showers(self) -> None:
        try:
            self._found = await download.fetch(async_get_clientsession(self.hass))
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError, TypeError) as err:
            _LOGGER.warning("Could not get the meteor showers, using %s: %s",
                            "the previous list" if self._found else "the built-in calendar", err)
            self._fetch_after = dt_util.utcnow() + timedelta(hours=6)
            return
        await self.async_request_refresh()

    def _showers(self, now) -> list:
        """The chosen shower list; the built-in one until a download has worked."""
        if self.cfg["meteors"]["source"] != "meteorshowercal":
            return SHOWERS
        if self._fetch_after is None or dt_util.utcnow() >= self._fetch_after:
            self._fetch_after = dt_util.utcnow() + timedelta(days=7)
            self.config_entry.async_create_background_task(self.hass, self._fetch_showers(), "firmament showers")
        return shower_dates(self._found, now.year, now.tzinfo) or SHOWERS

    async def _async_update_data(self) -> set[str]:
        now = dt_util.now()

        def state(entity_id: str) -> str | None:
            found = self.hass.states.get(entity_id)
            return found.state if found else None

        overrides = {k: state(self.cfg[k]["entity"]) for k in KINDS if self.cfg[k].get("entity")}
        meteors = self.cfg["meteors"]
        rate = None
        if meteors.get("rate_entity"):
            try:
                rate = float(state(meteors["rate_entity"]))
            except (TypeError, ValueError):
                pass
        if rate is not None and not math.isfinite(rate):
            rate = None
        showers = self._showers(now)
        shower = near_shower(now, meteors["window_days"], showers)
        factor = 1.0
        if shower and meteors["correct_height"]:
            factor = height_factor(shower[1], shower[2], now, self.hass.config.latitude, self.hass.config.longitude)
        # The sensor decides whether there are meteors; the height how many you would see
        expected = rate if rate is not None else shower[0] if shower else None
        self.meteor_rate = None if expected is None else round(expected * factor)
        sources = {}
        for kind in WEATHER_KINDS:
            if own := self.cfg[kind].get("weather_entity"):
                # Only snow looks at today's forecast
                sources[kind] = (state(own), await self._today(now, own) if kind == "snow" else None)
        current = state(self.weather)
        kmh, push = self._wind()
        general = self.cfg["general"]
        self.wind = push if general["real_wind"] else 0
        rain = state(self.cfg["rain"].get("weather_entity") or self.weather)
        self.boost = {"rain": 2} if rain == "pouring" else {}
        self.phase = round(elongation(now), 1)
        self.zodiac = zodiac(now.date())
        self.eclipse = eclipse(now, self.hass.config.latitude, self.hass.config.longitude)
        active = active_effects(
            self.cfg, current, await self._today(now, self.weather),
            state(general["sun_entity"]) == "below_horizon", now, overrides, rate, factor > 0, sources,
            kmh, await self._events(), self.eclipse is not None, showers,
        )
        def rule(kind: str, name: str):
            """The effect's own rule, or else the general one."""
            return self.cfg[kind].get(name, general[name])

        active = {k for k in active if not quiet(rule(k, "quiet_start"), rule(k, "quiet_end"), now)}
        self._since = {k: self._since.get(k, now) for k in active}
        return {k for k in active
                if not rule(k, "duration_minutes") or now - self._since[k] < timedelta(minutes=rule(k, "duration_minutes"))}

    @property
    def shown(self) -> list[str]:
        """What the screens should draw."""
        if self.demo != "off":
            return list(KINDS) if self.demo == "all" else [self.demo]
        return [k for k in KINDS if k in (self.data or set())] if self.enabled else []
