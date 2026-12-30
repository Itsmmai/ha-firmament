import pytest
from datetime import datetime
from zoneinfo import ZoneInfo

from homeassistant.core import SupportsResponse
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.firmament.const import DEFAULTS, DOMAIN, GROUPS, KINDS
from custom_components.firmament.logic import (
    active_effects, calendar_effects, height_factor, near_shower, in_list, parse_dates, quiet, show_dates, shower_dates, wind_kmh, wind_push,
)
from custom_components.firmament.astro import eclipse, elongation

TZ = ZoneInfo("Europe/Amsterdam")


def run(when, current="cloudy", today=None, night=True):
    return active_effects(DEFAULTS, current, today, night, datetime.fromisoformat(when).replace(tzinfo=TZ), {})


def test_logic():
    assert run("2026-12-29T15:00", today="snowy", night=False) == {"snow"}
    assert run("2027-01-03T22:00") == {"meteors"}
    assert run("2027-01-22T22:00") == {"moon"}
    assert run("2027-01-01T00:30") == {"fireworks"}
    assert run("2027-03-10T12:00", current="lightning-rainy", night=False) == {"thunder"}
    cloudy = ("cloudy", None, True, datetime(2027, 3, 10, 22, tzinfo=TZ), {})
    assert active_effects(DEFAULTS, *cloudy, 40) == {"meteors"}
    assert active_effects(DEFAULTS, *cloudy, 5) == set()
    assert active_effects(DEFAULTS, *cloudy, 80, False) == set()
    leiden = (52.16, 4.49)
    quadrantids = [height_factor(230, 49, datetime(2027, 1, d, h, tzinfo=TZ), *leiden) for d, h in ((3, 20), (4, 6))]
    assert 0.15 < quadrantids[0] < 0.3 < 0.85 < quadrantids[1]
    assert height_factor(0, -80, datetime(2027, 1, 3, tzinfo=TZ), *leiden) == 0
    assert near_shower(datetime(2027, 1, 3, 23, tzinfo=TZ), 1) == (80, 230, 49)
    own = {"thunder": ("lightning", None), "snow": (None, "snowy")}
    day = datetime(2027, 3, 10, 12, tzinfo=TZ)
    assert active_effects(DEFAULTS, "cloudy", None, False, day, {}, sources=own) == {"thunder", "snow"}
    assert active_effects(DEFAULTS, "lightning", "snowy", False, day, {}, sources={"thunder": ("sunny", None), "snow": ("sunny", None)}) == set()


def test_new_effects():
    every = {k: {**v, "enabled": True} if k != "general" else v for k, v in DEFAULTS.items()}

    def on(when, current=None, night=False, **more):
        return active_effects(every, current, None, night, datetime.fromisoformat(when).replace(tzinfo=TZ), {}, **more)

    assert on("2027-03-10T12:00", "hail") == {"hail"}
    assert on("2027-03-10T12:00", "sunny") == {"sun"}
    assert "stars" in on("2027-03-10T23:00", "clear-night", True)
    assert on("2027-03-10T12:00", wind_kmh=45) == {"wind"}
    assert on("2027-04-27T12:00") == {"confetti"}
    assert on("2027-03-10T12:00", events={"balloons", "nonsense"}) == {"balloons"}
    assert calendar_effects(["Roos jarig", "Feest sky:confetti.", "Geburtstag Max", "Anniversaire"]) == {"balloons", "confetti"}
    assert quiet(23, 7, datetime(2027, 1, 1, 2)) and not quiet(0, 0, datetime(2027, 1, 1, 2))
    assert wind_kmh(10, "m/s") == 36 and wind_kmh(None, None) == 0 and wind_push(60, 270) == 2.0
    assert set(KINDS) | {"general"} == set(DEFAULTS)


def test_moon_and_eclipses():
    def moon(when, phases):
        cfg = {**DEFAULTS, "moon": {**DEFAULTS["moon"], "phases": phases}}
        return "moon" in active_effects(cfg, None, None, True, datetime.fromisoformat(when).replace(tzinfo=TZ), {})

    # First quarter of 15 January 2027
    assert moon("2027-01-15T22:00", "quarters") and moon("2027-01-15T22:00", "all")
    assert not moon("2027-01-15T22:00", "full")
    assert abs(elongation(datetime(2027, 1, 22, 13, tzinfo=TZ)) - 180) < 2

    def seen(*when):
        return eclipse(datetime(*when, tzinfo=ZoneInfo("UTC")), 52.16, 4.49)

    solar = seen(2027, 8, 2, 9, 5)
    assert solar["type"] == "solar" and 0.35 < solar["amount"] < 0.43
    assert seen(2027, 8, 2, 8, 0) is None and seen(2027, 8, 2, 10, 15) is None
    assert seen(2028, 12, 31, 16, 50)["amount"] == 1.0
    assert seen(2028, 1, 12, 4, 13)["type"] == "lunar"
    assert seen(2028, 7, 6, 18, 20) is None  # moon still below the horizon
    assert seen(2027, 2, 20, 23, 13) is None  # penumbral only


async def test_flow_entities_options_and_websocket(hass, hass_ws_client, enable_custom_integrations):
    async def forecasts(call):
        from homeassistant.util import dt as dt_util
        return {"weather.x": {"forecast": [{"datetime": dt_util.now().isoformat(), "condition": "snowy"}]}}

    hass.services.async_register("weather", "get_forecasts", forecasts, supports_response=SupportsResponse.ONLY)
    hass.states.async_set("weather.x", "cloudy")
    assert await async_setup_component(hass, "http", {})

    from homeassistant.components.frontend import async_register_built_in_panel
    async_register_built_in_panel(hass, "lovelace", sidebar_title="Test", frontend_url_path="dashboard-test")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"weather_entity": "weather.x"})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    entry = result["result"]
    assert hass.states.get("binary_sensor.firmament_snow").state == "on"

    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "firmament/subscribe"})
    assert (await client.receive_json())["success"]
    assert "snow" in (await client.receive_json())["event"]["active"]

    await hass.services.async_call("switch", "turn_off", {"entity_id": "switch.firmament_show_effects"}, blocking=True)
    assert (await client.receive_json())["event"]["active"] == []
    await hass.services.async_call(
        "select", "select_option", {"entity_id": "select.firmament_demo", "option": "moon"}, blocking=True)
    assert (await client.receive_json())["event"]["active"] == ["moon"]

    paths = [("general",), *[(group, kind) for group, kinds in GROUPS.items() for kind in kinds]]
    for *menus, step in paths:
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        for menu in menus:
            flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": menu})
        flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": step})
        if step == "balloons":
            fields = [str(key) for key in flow["data_schema"].schema]
            assert "calendars" in fields
        assert flow["type"] == "form", step
        data = flow["data_schema"]({} if step == "general" else {"rules": {}})
        if step == "rain":
            data["rules"] = {"intensity": 0.5, "quiet_start": 23, "quiet_end": 7}
        if step == "general":
            options = next(v for k, v in flow["data_schema"].schema.items() if k == "dashboards").config["options"]
            assert [o["value"] for o in options] == ["dashboard-test", "lovelace"]
            data["dashboards"] = ["dashboard-test"]
        if step == "snow":
            data["enabled"] = False
        flow = await hass.config_entries.options.async_configure(flow["flow_id"], data)
        assert flow["type"] == "menu", step
        assert flow["step_id"] == (menus[0] if menus else "init")
        if menus:
            flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "init"})
        flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "done"})
        assert flow["type"] == "create_entry", step
        await hass.async_block_till_done()
    assert hass.states.get("binary_sensor.firmament_snow").state == "off"
    # Only the filled rules are kept; the other effects keep following General
    assert (entry.options["rain"]["intensity"], entry.options["rain"]["quiet_end"]) == (0.5, 7)
    assert "opacity" not in entry.options["rain"] and "intensity" not in entry.options["hail"]
    assert await hass.config_entries.async_unload(entry.entry_id)


def test_downloaded_showers_get_this_years_dates():
    found = [(283.15, 110, 229.6, 49.8), (140.0, 100, 48, 58), (262.2, 150, 112, 33)]
    assert [d[:2] for d in shower_dates(found, 2027, TZ)] == [(1, 3), (8, 12), (12, 14)]


def test_dates_are_typed_the_local_way():
    assert parse_dates("23-05, 01/01/2027 -", False) == "05-23, 2027-01-01"
    assert parse_dates("05-23", True) == "05-23"
    assert show_dates("12-24 12-25, 2027-05-23", False) == "24-12, 25-12, 23-05-2027"
    assert in_list("2027-05-23", datetime(2027, 5, 23, tzinfo=TZ))
    assert not in_list("2027-05-23", datetime(2028, 5, 23, tzinfo=TZ))
    for wrong in ("31-02", "05-23", "1-2-27"):
        with pytest.raises(ValueError):
            parse_dates(wrong, False)
