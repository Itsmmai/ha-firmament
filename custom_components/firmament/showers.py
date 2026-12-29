"""Shower list from meteorshowercal.com (CC BY 4.0). Only used when chosen; no location is sent."""

import asyncio

import aiohttp

from .const import VERSION

BASE = "https://meteorshowercal.com/api/v1"
MIN_ZHR = 10  # weaker showers are hardly noticed
HEADERS = {"User-Agent": f"Firmament/{VERSION} (+https://github.com/Itsmmai/ha-firmament)"}


async def fetch(session: aiohttp.ClientSession) -> list[tuple[float, int, float, float]]:
    """(solar longitude of the peak, zhr, right ascension, declination) per shower."""

    async def get(path: str) -> dict:
        async with session.get(BASE + path, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=15)) as response:
            response.raise_for_status()
            return await response.json()

    found = []
    for item in (await get("/showers"))["showers"]:
        if (item.get("zhr") or 0) < MIN_ZHR:
            continue
        await asyncio.sleep(1)  # the service asks for about one request a second
        shower = (await get(f"/shower/{item['code']}"))["shower"]
        radiant = shower["radiant"]
        found.append((float(shower["solLongPeak"]), int(shower["zhr"]),
                      float(radiant["raDeg"]), float(radiant["decDeg"])))
    return found
