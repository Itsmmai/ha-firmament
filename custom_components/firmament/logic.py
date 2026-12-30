"""Decides which effects apply. No Home Assistant imports."""

import re
from datetime import date, datetime, timedelta, timezone
import math

from .astro import elongation
from .astro import peak_time
from .const import DAYS

# Yearly meteor shower peaks: month, day, meteors per hour under ideal skies,
# and where they appear to come from (right ascension, declination in degrees).
# Rates and positions: IMO Meteor Shower Calendar 2027; dates are the usual peak evenings.
SHOWERS = [
    (1, 3, 80, 230, 49), (4, 22, 18, 271, 34), (5, 6, 50, 338, -1), (8, 12, 110, 48, 58),
    (10, 21, 20, 95, 16), (11, 17, 15, 152, 22), (12, 14, 150, 112, 33), (12, 22, 10, 217, 76),
]
# Chinese New Year's Day
LUNAR_NEW_YEAR = {
    year: date(year, month, day) for year, month, day in (
        (2026, 2, 17), (2027, 2, 6), (2028, 1, 26), (2029, 2, 13), (2030, 2, 3), (2031, 1, 23), (2032, 2, 11), (2033, 1, 31),
        (2034, 2, 19), (2035, 2, 8), (2036, 1, 28), (2037, 2, 15), (2038, 2, 4), (2039, 1, 24), (2040, 2, 12))
}
PHASE_DAY = 12.19  # degrees the moon phase moves per day


def moon_shows(cfg: dict, now: datetime) -> bool:
    """Whether the current moon phase is one that was asked for."""
    phase, window = elongation(now), cfg["window_days"] * PHASE_DAY
    if cfg["phases"] == "all":
        return 12 < phase < 348  # around new moon there is nothing to see
    targets = (90, 180, 270) if cfg["phases"] == "quarters" else (180,)
    return any(abs(phase - target) <= window for target in targets)


def in_list(dates: str, now: datetime) -> bool:
    listed = (dates or "").replace(",", " ").split()
    return now.strftime("%m-%d") in listed or now.strftime("%Y-%m-%d") in listed


def shower_dates(found: list, year: int, tz) -> list:
    """Downloaded showers in the shape of SHOWERS, for this year."""
    dated = []
    for longitude, rate, ra, dec in found:
        # A shower belongs to the evening closest to its peak (23:00)
        evening = peak_time(year, longitude).astimezone(tz) - timedelta(hours=11)
        dated.append((evening.month, evening.day, rate, ra, dec))
    return dated


def lunar_year(day: date) -> int:
    """The year of the Chinese New Year that is being celebrated or comes next."""
    start = LUNAR_NEW_YEAR.get(day.year)
    return day.year + 1 if start and day > start + timedelta(days=15) else day.year


def zodiac(day: date) -> int:
    """Animal of that year: 0 rat, 1 ox, ... 11 pig."""
    return (lunar_year(day) - 2020) % 12


def lanterns_time(days: float, now: datetime) -> bool:
    """From New Year's Eve for as many days of the new year as asked."""
    start = LUNAR_NEW_YEAR.get(now.year)
    return bool(start) and -1 <= (now.date() - start).days < days


def parse_dates(text: str, month_first: bool) -> str:
    """Typed dates to the stored form. 23-05 is every year, 23-05-2027 only once."""
    stored = []
    for word in re.split(r"[,;\s]+", text or ""):
        if not any(char.isdigit() for char in word):
            continue
        parts = re.split(r"[-/.]", word)
        if len(parts) not in (2, 3) or not all(part.isdigit() for part in parts):
            raise ValueError(word)
        day, month = (int(parts[1]), int(parts[0])) if month_first else (int(parts[0]), int(parts[1]))
        if len(parts) == 3 and len(parts[2]) != 4:
            raise ValueError(word)
        year = int(parts[2]) if len(parts) == 3 else 2028  # a leap year, so 29-02 is allowed
        datetime(year, month, day)
        stored.append(f"{year}-{month:02}-{day:02}" if len(parts) == 3 else f"{month:02}-{day:02}")
    return ", ".join(stored)


def show_dates(stored: str, month_first: bool) -> str:
    """Stored dates in the local way of writing."""
    shown = []
    for word in (stored or "").replace(",", " ").split():
        parts = word.split("-")
        year, month, day = ([""] + parts)[-3:]
        pair = [month, day] if month_first else [day, month]
        shown.append("-".join(pair + ([year] if year else [])))
    return ", ".join(shown)


def near_shower(now: datetime, window: float, showers: list = SHOWERS) -> tuple[int, int, int] | None:
    """Strongest shower around now as (estimated rate, ra, dec)."""
    best = None
    for year in (now.year - 1, now.year, now.year + 1):
        for month, day, peak_rate, ra, dec in showers:
            peak = now.replace(year=year, month=month, day=day, hour=23, minute=0, second=0, microsecond=0)
            days = abs((now - peak).total_seconds()) / 86400
            if days <= window + 0.01:
                found = (round(peak_rate / (1 + days)), ra, dec)
                best = max(best or found, found)
    return best


def height_factor(ra: float, dec: float, now: datetime, lat: float, lon: float) -> float:
    """0 when the radiant is below the horizon, 1 when it is straight overhead."""
    days = (now - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    hour_angle = math.radians(280.46061837 + 360.98564736629 * days + lon - ra)
    lat, dec = math.radians(lat), math.radians(dec)
    return max(0.0, math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(hour_angle))


def fireworks_time(cfg: dict, now: datetime) -> bool:
    start, end = int(cfg["start"]), int(cfg["end"])
    hour = now.hour
    inside = start <= hour < end if start <= end else hour >= start or hour < end
    if not inside:
        return False
    # After midnight the date of the evening it started counts
    evening = now - timedelta(days=1) if start > end and hour < end else now
    return evening.strftime("%m-%d") == "12-31" or in_list(cfg["extra_dates"], evening)


def active_effects(cfg: dict, current: str | None, today: str | None, night: bool,
                   now: datetime, overrides: dict[str, str], rate: float | None = None,
                   radiant_up: bool = True,
                   sources: dict[str, tuple[str | None, str | None]] | None = None,
                   wind_kmh: float = 0, events: set[str] | frozenset = frozenset(),
                   eclipse: bool = False,
                   showers: list = SHOWERS) -> set[str]:
    """overrides holds the state of a custom trigger entity per effect.

    rate is the reading of the meteor sensor; None means: use the calendar.
    """
    def weather(kind: str) -> tuple[str | None, str | None]:
        """(current, today) from the effect's own weather entity, else the default one."""
        return (sources or {}).get(kind, (current, today))

    snow = cfg["snow"]
    snow_now, snow_today = weather("snow")
    snowy = {"snowy", "snowy-rainy"} if snow["sleet"] else {"snowy"}
    moon, meteors = cfg["moon"], cfg["meteors"]
    rules = {
        "snow": lambda: (snow["when"] != "now" and snow_today in snowy) or (snow["when"] != "today" and snow_now in snowy),
        "thunder": lambda: weather("thunder")[0] in ("lightning", "lightning-rainy"),
        "rain": lambda: weather("rain")[0] in ("rainy", "pouring", "lightning-rainy"),
        "fog": lambda: weather("fog")[0] == "fog",
        "moon": lambda: (night or not moon["night_only"]) and moon_shows(moon, now),
        "eclipse": lambda: eclipse,
        "meteors": lambda: radiant_up and (night or not meteors["night_only"])
        and (rate >= meteors["min_rate"] if rate is not None else
             near_shower(now, meteors["window_days"], showers) is not None or in_list(meteors["extra_dates"], now)),
        "fireworks": lambda: fireworks_time(cfg["fireworks"], now),
        "hail": lambda: weather("hail")[0] == "hail",
        "wind": lambda: weather("wind")[0] in ("windy", "windy-variant") or wind_kmh >= cfg["wind"]["min_speed"],
        "clouds": lambda: weather("clouds")[0] in ("cloudy", "partlycloudy"),
        "sun": lambda: not night and weather("sun")[0] == "sunny",
        "stars": lambda: night and weather("stars")[0] in ("clear-night", "sunny"),
        "lanterns": lambda: lanterns_time(cfg["lanterns"]["days"], now),
    }
    for kind in DAYS:
        rules[kind] = lambda kind=kind: in_list(cfg[kind]["dates"], now)
    return {
        kind for kind, rule in rules.items()
        if cfg[kind]["enabled"] and (overrides[kind] == "on" if kind in overrides else kind in events or rule())
    }


BIRTHDAY_WORDS = ("verjaardag", "jarig", "birthday", "geburtstag", "anniversaire")


def calendar_effects(summaries: list[str]) -> set[str]:
    """Effects asked for by running calendar events: a birthday, or a sky:<effect> tag."""
    found = set()
    for text in (s.lower() for s in summaries):
        if any(word in text for word in BIRTHDAY_WORDS):
            found.add("balloons")
        found.update(word[4:].strip(".,;)]") for word in text.split() if word.startswith("sky:"))
    return found


def quiet(start: float, end: float, now: datetime) -> bool:
    """Quiet hours; equal start and end means none."""
    start, end = int(start), int(end)
    if start <= end:
        return start <= now.hour < end
    return now.hour >= start or now.hour < end


def wind_kmh(speed, unit: str | None) -> float:
    factor = {"m/s": 3.6, "mph": 1.609, "kn": 1.852, "ft/s": 1.097}.get(unit, 1)
    try:
        value = float(speed) * factor
    except (TypeError, ValueError):
        return 0
    return value if math.isfinite(value) else 0


def wind_push(kmh: float, bearing) -> float:
    """Horizontal push on screen (-3..3); west wind blows to the right."""
    try:
        angle = math.radians(float(bearing))
    except (TypeError, ValueError):
        return 0
    push = -math.sin(angle) * min(kmh, 90) / 30
    return round(push, 1) if math.isfinite(push) else 0
