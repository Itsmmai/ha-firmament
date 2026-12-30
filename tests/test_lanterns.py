from datetime import date, datetime, timedelta, timezone

from custom_components.firmament.astro import elongation
from custom_components.firmament.logic import LUNAR_NEW_YEAR, lanterns_time, zodiac


def test_new_year_falls_on_a_new_moon():
    """Every date in the table is within a day of a calculated new moon."""
    for day in LUNAR_NEW_YEAR.values():
        noon = datetime(day.year, day.month, day.day, 4, tzinfo=timezone.utc)
        assert min(elongation(noon), 360 - elongation(noon)) < 15, day


def test_days_and_animal():
    start = datetime(2027, 2, 6, 12)
    assert lanterns_time(1, start - timedelta(days=1))
    assert lanterns_time(1, start)
    assert not lanterns_time(1, start + timedelta(days=1))
    assert lanterns_time(15, start + timedelta(days=14))
    assert not lanterns_time(1, start - timedelta(days=2))
    assert zodiac(date(2026, 12, 30)) == 7  # goat is next
    assert zodiac(date(2027, 3, 1)) == 8    # monkey is next
