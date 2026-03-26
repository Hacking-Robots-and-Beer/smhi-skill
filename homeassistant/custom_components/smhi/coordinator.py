"""Data coordinator for the SMHI Weather integration."""
from __future__ import annotations

import logging
from collections import defaultdict
from datetime import timedelta

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_LAT, CONF_LON, DOMAIN, SMHI_API_URL, UPDATE_INTERVAL_MINUTES, WSYMB2

_LOGGER = logging.getLogger(__name__)

TIMEOUT = aiohttp.ClientTimeout(total=15)


def _get_param(params: list, name: str):
    """Extract the first value for a parameter by name."""
    for p in params:
        if p["name"] == name:
            vals = p.get("values", [])
            return vals[0] if vals else None
    return None


def _parse_entry(entry: dict) -> dict:
    """Parse a single timeSeries entry into a flat dict."""
    params = entry.get("parameters", [])
    wsymb = _get_param(params, "Wsymb2")
    return {
        "valid_time": entry.get("validTime"),
        "temperature": _get_param(params, "t"),
        "wind_speed": _get_param(params, "ws"),
        "wind_gust": _get_param(params, "gust"),
        "wind_direction": _get_param(params, "wd"),
        "humidity": _get_param(params, "r"),
        "pressure": _get_param(params, "msl"),
        "condition": WSYMB2.get(int(wsymb), "Unknown") if wsymb is not None else None,
        "precipitation": _get_param(params, "pmean"),
        "visibility": _get_param(params, "vis"),
        "thunderstorm_probability": _get_param(params, "tstm"),
    }


def _build_forecast(time_series: list) -> list:
    """Build a 10-day daily forecast from a timeSeries list."""
    by_date: dict[str, list] = defaultdict(list)
    for entry in time_series:
        valid_time = entry.get("validTime", "")
        if valid_time:
            by_date[valid_time[:10]].append(entry)

    forecast = []
    for date in sorted(by_date.keys())[:10]:
        entries = by_date[date]
        parsed = [_parse_entry(e) for e in entries]

        temps = [p["temperature"] for p in parsed if p["temperature"] is not None]
        winds = [p["wind_speed"] for p in parsed if p["wind_speed"] is not None]
        precips = [p["precipitation"] for p in parsed if p["precipitation"] is not None]

        # Pick entry closest to 12:00 UTC as representative condition
        noon = date + "T12:00:00Z"
        rep = min(entries, key=lambda e: abs(e.get("validTime", "") > noon))
        rep_condition = _parse_entry(rep)["condition"]

        forecast.append({
            "date": date,
            "temp_min": round(min(temps), 1) if temps else None,
            "temp_max": round(max(temps), 1) if temps else None,
            "condition": rep_condition,
            "precipitation": round(sum(precips) / len(precips), 2) if precips else 0.0,
            "wind_speed": round(sum(winds) / len(winds), 1) if winds else None,
        })

    return forecast


class SmhiCoordinator(DataUpdateCoordinator):
    """Fetches current weather and forecast data from SMHI."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=UPDATE_INTERVAL_MINUTES),
        )
        self.lat: float = entry.data[CONF_LAT]
        self.lon: float = entry.data[CONF_LON]

    async def _async_update_data(self) -> dict:
        url = SMHI_API_URL.format(lat=self.lat, lon=self.lon)
        try:
            async with aiohttp.ClientSession(timeout=TIMEOUT) as session:
                async with session.get(url) as r:
                    r.raise_for_status()
                    data = await r.json(content_type=None)
        except aiohttp.ClientError as err:
            raise UpdateFailed(f"Network error: {err}") from err

        time_series = data.get("timeSeries", [])
        if not time_series:
            raise UpdateFailed("No forecast data in SMHI response")

        current = _parse_entry(time_series[0])
        forecast = _build_forecast(time_series[1:])

        return {
            "current": current,
            "forecast": forecast,
            "approved_time": data.get("approvedTime"),
        }
