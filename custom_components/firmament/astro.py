"""Low-precision positions of sun and moon, for moon phases and eclipses.

Main terms of the series in J. Meeus, Astronomical Algorithms. No Home Assistant imports.
"""

from datetime import datetime, timedelta, timezone
import math

EPOCH = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
DELTA_T = 74  # seconds between clock time and astronomical time
EARTH, SUN, MOON, AU = 6378.14, 695700.0, 1737.4, 149597870.7
TILT = math.radians(23.4393)

# Multiples of D, M, M', F and the size of the term
LON = """0010 6288774;20-10 1274027;2000 658314;0020 213618;0100 -185116;0002 -114332;20-20 58793;2-1-10 57066
2010 53322;2-100 45758;01-10 -40923;1000 -34720;0110 -30383;200-2 15327;0012 -12528;001-2 10980;40-10 10675
0030 10034;40-20 8548;21-10 -7888;2100 -6766;10-10 -5163"""
LAT = """0001 5128122;0011 280602;001-1 277693;200-1 173237;20-11 55413;20-1-1 46271;2001 32573;0021 17198
201-1 9266;002-1 8822;2-10-1 8216;20-2-1 4324;2011 4200"""
DIST = """0010 -20905355;20-10 -3699111;2000 -2955968;0020 -569925;0100 48888;0002 -3149;20-20 246158
2-1-10 -152138;2010 -170733;2-100 -204586;01-10 -129620;1000 108743;0110 104755;200-2 10321;001-2 79661"""


def _terms(table: str) -> list[tuple[list[int], int]]:
    found = []
    for row in table.replace("\n", ";").split(";"):
        key, size = row.split()
        multiples, sign = [], 1
        for char in key:
            if char == "-":
                sign = -1
            else:
                multiples.append(sign * int(char))
                sign = 1
        found.append((multiples, int(size)))
    return found


LON_TERMS, LAT_TERMS, DIST_TERMS = _terms(LON), _terms(LAT), _terms(DIST)


def _positions(now: datetime) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """(ecliptic longitude, latitude, distance in km) of sun and moon."""
    t = ((now - EPOCH).total_seconds() + DELTA_T) / 86400 / 36525
    args = [math.radians(a + b * t) for a, b in (
        (297.8501921, 445267.1114034), (357.5291092, 35999.0502909),
        (134.9633964, 477198.8675055), (93.2720950, 483202.0175233))]

    def total(terms, wave):
        return sum(size * wave(sum(k * a for k, a in zip(multiples, args))) for multiples, size in terms)

    moon = (math.radians((218.3164477 + 481267.88123421 * t + total(LON_TERMS, math.sin) / 1e6) % 360),
            math.radians(total(LAT_TERMS, math.sin) / 1e6),
            385000.56 + total(DIST_TERMS, math.cos) / 1000)
    m = args[1]
    centre = (1.914602 - 0.004817 * t) * math.sin(m) + 0.019993 * math.sin(2 * m) + 0.000289 * math.sin(3 * m)
    sun = (math.radians((280.46646 + 36000.76983 * t + centre - 0.0057) % 360), 0.0,
           AU * (1.00014 - 0.01671 * math.cos(m) - 0.00014 * math.cos(2 * m)))
    return sun, moon


def _vector(lon: float, lat: float, dist: float) -> tuple[float, float, float]:
    """Ecliptic position to equatorial x, y, z in km."""
    x, y, z = math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)
    return (dist * x, dist * (y * math.cos(TILT) - z * math.sin(TILT)),
            dist * (y * math.sin(TILT) + z * math.cos(TILT)))


def _sky(vector, now: datetime, lat: float, lon: float) -> tuple[float, float, float]:
    """(altitude, azimuth, distance) seen from the surface at this place."""
    days = (now - EPOCH).total_seconds() / 86400
    local = math.radians(280.46061837 + 360.98564736629 * days + lon)
    phi = math.radians(lat)
    up = (math.cos(phi) * math.cos(local), math.cos(phi) * math.sin(local), math.sin(phi))
    east = (-math.sin(local), math.cos(local), 0.0)
    north = (-math.sin(phi) * math.cos(local), -math.sin(phi) * math.sin(local), math.cos(phi))
    seen = [v - EARTH * u for v, u in zip(vector, up)]
    dist = math.hypot(*seen)

    def dot(axis):
        return sum(a * b for a, b in zip(seen, axis)) / dist

    return math.asin(max(-1.0, min(1.0, dot(up)))), math.atan2(dot(east), dot(north)), dist


def _offset(centre, other) -> tuple[float, float]:
    """Where `other` is seen next to `centre`, in radians: right and down."""
    right = (other[1] - centre[1] + math.pi) % (2 * math.pi) - math.pi
    return right * math.cos(centre[0]), centre[0] - other[0]


def peak_time(year: int, sun_longitude: float) -> datetime:
    """When the sun reaches this J2000 longitude in this year: the moment a shower peaks."""
    target = sun_longitude + 0.01397 * (year - 2000)  # precession since 2000
    degree = timedelta(days=365.2422 / 360)
    # On January 1 the sun stands at about 280.5 degrees
    when = datetime(year, 1, 1, 12, tzinfo=timezone.utc) + (target - 280.5) % 360 * degree
    for _ in range(4):
        sun = math.degrees(_positions(when)[0][0])
        when += ((target - sun + 180) % 360 - 180) * degree
    return when


def elongation(now: datetime) -> float:
    """Moon phase in degrees: 0 new, 90 first quarter, 180 full, 270 last quarter."""
    sun, moon = _positions(now)
    return math.degrees(moon[0] - sun[0]) % 360


def _covered(distance: float, sun: float, moon: float) -> float:
    """Part of the sun's disk hidden by the moon (0..1)."""
    if distance >= sun + moon:
        return 0.0
    if distance <= abs(moon - sun):
        return min(1.0, (moon / sun) ** 2)
    a = sun * sun * math.acos((distance**2 + sun**2 - moon**2) / (2 * distance * sun))
    b = moon * moon * math.acos((distance**2 + moon**2 - sun**2) / (2 * distance * moon))
    c = 0.5 * math.sqrt((-distance + sun + moon) * (distance + sun - moon)
                        * (distance - sun + moon) * (distance + sun + moon))
    return (a + b - c) / (math.pi * sun * sun)


def eclipse(now: datetime, lat: float, lon: float) -> dict | None:
    """The eclipse that can be seen here right now, else None.

    Penumbral lunar eclipses are left out: you can hardly see them.
    dx, dy: centre of the covering disk next to the covered one, in radii of the covered one.
    ratio: radius of the covering disk in the same unit. amount: how much is covered (0..1).
    """
    sun, moon = _positions(now)
    sun_xyz, moon_xyz = _vector(*sun), _vector(*moon)
    sun_seen, moon_seen = _sky(sun_xyz, now, lat, lon), _sky(moon_xyz, now, lat, lon)

    right, down = _offset(sun_seen, moon_seen)
    sun_radius, moon_radius = math.asin(SUN / sun_seen[2]), math.asin(MOON / moon_seen[2])
    amount = _covered(math.hypot(right, down), sun_radius, moon_radius)
    if amount > 0.005 and sun_seen[0] > -0.01:
        return {"type": "solar", "amount": round(amount, 3), "dx": round(right / sun_radius, 2),
                "dy": round(down / sun_radius, 2), "ratio": round(moon_radius / sun_radius, 3)}

    # Lunar: the earth's shadow lies opposite the sun
    shadow = _sky(tuple(-v / sun[2] * moon[2] for v in sun_xyz), now, lat, lon)
    right, down = _offset(moon_seen, shadow)
    radius = math.asin(MOON / moon[2])
    umbra = 1.02 * (0.99834 * math.asin(EARTH / moon[2]) - math.asin(SUN / sun[2]) + math.asin(EARTH / sun[2]))
    amount = (umbra + radius - math.hypot(right, down)) / (2 * radius)
    if amount > 0.005 and moon_seen[0] > 0:
        return {"type": "lunar", "amount": round(min(amount, 1.0), 3), "dx": round(right / radius, 2),
                "dy": round(down / radius, 2), "ratio": round(umbra / radius, 3)}
    return None
