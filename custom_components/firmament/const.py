"""Constants and default settings."""

DOMAIN = "firmament"
VERSION = "1.3.0"
GROUPS = {
    "weather": ["snow", "rain", "thunder", "fog", "hail", "wind", "clouds", "sun", "stars"],
    "sky": ["moon", "eclipse", "meteors", "fireworks"],
    "days": ["balloons", "confetti", "hearts", "halloween", "sinterklaas", "christmas", "lanterns"],
}
WEATHER_KINDS = GROUPS["weather"]
KINDS = [kind for group in GROUPS.values() for kind in group]
# Default dates (stored as MM-DD or YYYY-MM-DD) of the effects that only look at the calendar date
DAYS = {"balloons": "", "confetti": "04-27", "hearts": "02-14", "halloween": "10-31",
        "sinterklaas": "12-05", "christmas": "12-24, 12-25, 12-26"}

# Effects that have an amount or a frequency of their own to change
SCALABLE = ["snow", "rain", "thunder", "hail", "wind", "clouds", "stars", "meteors", "fireworks",
            "balloons", "confetti", "hearts", "halloween", "sinterklaas", "lanterns"]

DEFAULTS: dict[str, dict] = {
    "general": {"sun_entity": "sun.sun", "opacity": 0.85, "fps": 30, "duration_minutes": 0,
                "reduced_motion": True, "dashboards": [], "exclude_dashboards": [], "hidden_users": [],
                "intensity": 1.0, "real_wind": True, "quiet_start": 0, "quiet_end": 0, "play_seconds": 0},
    "snow": {"enabled": True, "when": "today", "sleet": False, "amount": 120, "speed": 1.0, "size": 1.0, "wind": 0.3},
    "thunder": {"enabled": True, "interval": 12, "brightness": 0.35},
    "rain": {"enabled": False, "amount": 150, "speed": 1.0},
    "fog": {"enabled": False, "density": 0.35},
    "moon": {"enabled": True, "window_days": 1.0, "night_only": True, "size": 150, "position": "right",
             "phases": "full"},
    "eclipse": {"enabled": False, "size": 150, "position": "right"},
    "meteors": {"enabled": True, "source": "builtin", "window_days": 1, "night_only": True, "per_minute": 12, "min_rate": 40, "correct_height": True,
                "extra_dates": ""},
    "fireworks": {"enabled": True, "start": 23, "end": 2, "interval": 1.5, "extra_dates": ""},
    "hail": {"enabled": False},
    "wind": {"enabled": False, "min_speed": 40},
    "clouds": {"enabled": False},
    "sun": {"enabled": False},
    "stars": {"enabled": False},
    "lanterns": {"enabled": False, "days": 1},
    **{kind: {"enabled": False, "dates": dates} for kind, dates in DAYS.items()},
}
