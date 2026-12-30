from functools import partial

import voluptuous as vol

from homeassistant.components.frontend import DATA_PANELS
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.config_entries import ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector

from .const import DAYS, DEFAULTS, DOMAIN, GROUPS, KINDS, SCALABLE, WEATHER_KINDS
from .logic import parse_dates, show_dates

BOOL = selector.BooleanSelector()
TEXT = selector.TextSelector()


def num(low: float, high: float, step: float = 1):
    return selector.NumberSelector(selector.NumberSelectorConfig(min=low, max=high, step=step, mode="slider"))


def pick(key: str, options: list[str]):
    return selector.SelectSelector(selector.SelectSelectorConfig(options=options, translation_key=key, mode="dropdown"))


async def dashboards(hass):
    """Dropdown with dashboards and their tabs; stores the part of the URL the screens compare with."""
    options = []
    lovelace = hass.data.get(LOVELACE_DATA)
    for path, panel in hass.data.get(DATA_PANELS, {}).items():
        if panel.component_name != "lovelace":
            continue
        title = panel.sidebar_title or path
        options.append(selector.SelectOptionDict(value=path, label=f"{title} (/{path})"))
        board = lovelace.dashboards.get(path) if lovelace else None
        if board is None:
            continue
        try:
            config = await board.async_load(False)
        except HomeAssistantError:
            continue
        options += [
            selector.SelectOptionDict(value=f"{path}/{view['path']}", label=f"{title} › {view.get('title') or view['path']}")
            for view in config.get("views", []) if view.get("path")
        ]
    return selector.SelectSelector(selector.SelectSelectorConfig(
        options=options, multiple=True, custom_value=True, mode="dropdown"))


async def users(hass):
    """Dropdown with the people who can log in; stores their user ids."""
    options = [
        selector.SelectOptionDict(value=user.id, label=user.name or user.id)
        for user in await hass.auth.async_get_users()
        if user.is_active and not user.system_generated
    ]
    return selector.SelectSelector(selector.SelectSelectorConfig(options=options, multiple=True, mode="dropdown"))


def entity(domain: str | list[str] | None = None):
    config = selector.EntitySelectorConfig(domain=domain) if domain else selector.EntitySelectorConfig()
    return selector.EntitySelector(config)


DATE_FIELDS = {"dates", "extra_dates"}
DASHBOARD_LISTS = ("dashboards", "exclude_dashboards")
FIELDS = {
    "general": {
        "sun_entity": entity("sun"), "opacity": num(0.1, 1, 0.05), "fps": num(10, 60, 5),
        "duration_minutes": num(0, 240, 5), "reduced_motion": BOOL,
        "intensity": num(0.25, 2, 0.25), "real_wind": BOOL, "quiet_start": num(0, 23), "quiet_end": num(0, 23),
        "play_seconds": num(0, 300, 5),
        "dashboards": selector.SelectSelector(selector.SelectSelectorConfig(options=[], multiple=True, custom_value=True)),
        "exclude_dashboards": selector.SelectSelector(selector.SelectSelectorConfig(options=[], multiple=True, custom_value=True)),
        "hidden_users": selector.SelectSelector(selector.SelectSelectorConfig(options=[], multiple=True)),
    },
    "snow": {"when": pick("when", ["today", "now", "both"]), "sleet": BOOL, "amount": num(20, 400, 10),
             "speed": num(0.2, 3, 0.1), "size": num(0.5, 3, 0.1), "wind": num(-2, 2, 0.1)},
    "thunder": {"interval": num(3, 60), "brightness": num(0.05, 0.6, 0.05)},
    "rain": {"amount": num(30, 500, 10), "speed": num(0.3, 2, 0.1)},
    "fog": {"density": num(0.1, 0.7, 0.05)},
    "moon": {"window_days": num(0.5, 3, 0.5), "night_only": BOOL, "size": num(30, 300, 10),
             "position": pick("position", ["right", "left"]), "phases": pick("phases", ["full", "quarters", "all"])},
    "eclipse": {"size": num(30, 300, 10), "position": pick("position", ["right", "left"])},
    "meteors": {"source": pick("source", ["builtin", "meteorshowercal"]), "window_days": num(0, 4), "night_only": BOOL, "per_minute": num(1, 60),
                "min_rate": num(1, 150), "correct_height": BOOL, "extra_dates": TEXT},
    "fireworks": {"start": num(0, 23), "end": num(0, 23), "interval": num(0.5, 10, 0.5), "extra_dates": TEXT},
    "hail": {}, "wind": {"min_speed": num(10, 100, 5)}, "clouds": {}, "sun": {}, "stars": {}, "lanterns": {"days": num(1, 16)},
    **{kind: {"dates": TEXT} for kind in DAYS},
}


def box(low: float, high: float, step: float = 1):
    """A number that may stay empty."""
    return selector.NumberSelector(selector.NumberSelectorConfig(min=low, max=high, step=step, mode="box"))


# Rules an effect can have of its own; left empty it follows the general setting
RULES = {
    "intensity": box(0.1, 2, 0.05), "opacity": box(0.1, 1, 0.05), "duration_minutes": box(0, 240),
    "play_seconds": box(0, 300), "quiet_start": box(0, 23), "quiet_end": box(0, 23),
}


class FirmamentConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="Firmament", data=user_input)
        schema = vol.Schema({vol.Required("weather_entity"): entity("weather")})
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            # The update listener reloads the entry
            self.hass.config_entries.async_update_entry(entry, data=user_input)
            return self.async_abort(reason="reconfigure_successful")
        schema = vol.Schema({vol.Required("weather_entity", default=entry.data["weather_entity"]): entity("weather")})
        return self.async_show_form(step_id="reconfigure", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return FirmamentOptionsFlow()


class FirmamentOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input=None):
        return self.async_show_menu(step_id="init", menu_options=["general", *GROUPS, "done"])

    async def async_step_done(self, user_input=None):
        return self.async_create_entry(data=dict(self.config_entry.options))

    async def async_step_weather(self, user_input=None):
        return self.async_show_menu(step_id="weather", menu_options=[*GROUPS["weather"], "init"])

    async def async_step_sky(self, user_input=None):
        return self.async_show_menu(step_id="sky", menu_options=[*GROUPS["sky"], "init"])

    async def async_step_days(self, user_input=None):
        return self.async_show_menu(step_id="days", menu_options=[*GROUPS["days"], "init"])

    async def _section(self, key: str, user_input):
        month_first = self.hass.config.country == "US"
        errors = {}
        typed = {}
        if user_input is not None:
            user_input = dict(user_input)
            rules = user_input.pop("rules", {})
            # An emptied text field is left out by the form; keep it empty instead of the default
            user_input = {**{name: "" for name, field in FIELDS[key].items() if field is TEXT}, **user_input}
            typed = dict(user_input)
            for name in DATE_FIELDS & user_input.keys():
                try:
                    user_input[name] = parse_dates(user_input[name], month_first)
                except ValueError:
                    errors[name] = "invalid_date"
        if user_input is not None and not errors:
            # Only what was filled in, so the rest keeps following the general settings
            user_input.update({name: value for name, value in rules.items() if value not in (None, "", [])})
            # Save right away and go back to the menu the user came from
            self.hass.config_entries.async_update_entry(
                self.config_entry, options={**self.config_entry.options, key: user_input})
            group = next((name for name, kinds in GROUPS.items() if key in kinds), "init")
            return await getattr(self, f"async_step_{group}")()
        values = {**DEFAULTS[key], **self.config_entry.options.get(key, {})}
        for name in DATE_FIELDS & values.keys():
            values[name] = show_dates(values[name], month_first)
        values.update(typed)  # after a mistake, keep what was typed
        if typed:
            values = {**{k: v for k, v in values.items() if k not in (*RULES, *DASHBOARD_LISTS)}, **typed, **rules}
        fields = {}
        if key in KINDS:
            fields[vol.Required("enabled", default=values["enabled"])] = BOOL
        for name, field in FIELDS[key].items():
            if name in DASHBOARD_LISTS:
                field = await dashboards(self.hass)
            if name == "hidden_users":
                field = await users(self.hass)
                # Users that are gone would make the form refuse the value
                known = {option["value"] for option in field.config["options"]}
                values[name] = [user for user in values[name] if user in known]
            if field is TEXT:
                # Required would make the form refuse an empty value
                fields[vol.Optional(name, description={"suggested_value": values[name]})] = field
            else:
                fields[vol.Required(name, default=values[name])] = field
        if key == "balloons":
            suggested = {"suggested_value": values.get("calendars", [])}
            fields[vol.Optional("calendars", description=suggested)] = selector.EntitySelector(
                selector.EntitySelectorConfig(domain="calendar", multiple=True))
        if key in WEATHER_KINDS:
            suggested = {"suggested_value": values.get("weather_entity")}
            fields[vol.Optional("weather_entity", description=suggested)] = entity("weather")
        if key == "meteors":
            suggested = {"suggested_value": values.get("rate_entity")}
            fields[vol.Optional("rate_entity", description=suggested)] = entity(["sensor", "number", "input_number"])
        if key in KINDS:
            suggested = {"suggested_value": values.get("entity")}
            fields[vol.Optional("entity", description=suggested)] = entity()
        if key in KINDS:
            own = {name: field for name, field in RULES.items() if name != "intensity" or key in SCALABLE}
            own.update({name: await dashboards(self.hass) for name in DASHBOARD_LISTS})
            fields[vol.Required("rules")] = section(vol.Schema({
                vol.Optional(name, description={"suggested_value": values.get(name)}): field
                for name, field in own.items()
            }), {"collapsed": not any(name in values for name in own)})
        yearly = "05-23" if month_first else "23-05"
        return self.async_show_form(
            step_id=key, data_schema=vol.Schema(fields), errors=errors,
            description_placeholders={"yearly": yearly, "once": f"{yearly}-2027"})

    def __getattr__(self, name: str):
        """async_step_<section> for the general settings and every effect."""
        key = name.removeprefix("async_step_")
        if key != name and key in ("general", *KINDS):
            return partial(self._section, key)
        raise AttributeError(name)
