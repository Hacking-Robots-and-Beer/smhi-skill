#!/usr/bin/env python3
"""SMHI skill: fetches current weather and 10-day forecast from SMHI Open Data API."""

import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

try:
    import requests as _requests_lib

    def _fetch_url(url):
        r = _requests_lib.get(url, timeout=15)
        r.raise_for_status()
        return r.json()

except ImportError:
    import urllib.request
    import urllib.error

    def _fetch_url(url):
        req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())


DEFAULT_LAT = 59.33
DEFAULT_LON = 18.07

SMHI_API_URL = (
    "https://opendata-download-metfcst.smhi.se/api/category/pmp3g/version/2"
    "/geotype/point/lon/{lon}/lat/{lat}/data.json"
)

WSYMB2 = {
    1: "Clear sky",
    2: "Nearly clear sky",
    3: "Variable cloudiness",
    4: "Half cloudy",
    5: "Cloudy",
    6: "Overcast",
    7: "Fog",
    8: "Light rain shower",
    9: "Moderate rain shower",
    10: "Heavy rain shower",
    11: "Light sleet shower",
    12: "Moderate sleet shower",
    13: "Light snow shower",
    14: "Moderate snow shower",
    15: "Light rain",
    16: "Moderate rain",
    17: "Heavy rain",
    18: "Light sleet",
    19: "Moderate sleet",
    20: "Light snowfall",
    21: "Moderate snowfall",
    22: "Heavy snowfall",
    23: "Thunder",
    24: "Thunder with light rain",
    25: "Thunder with heavy rain",
    26: "Thunder with sleet",
    27: "Thunder with heavy sleet",
}


def _get_param(params, name):
    """Extract the first value for a parameter by name."""
    for p in params:
        if p["name"] == name:
            vals = p.get("values", [])
            return vals[0] if vals else None
    return None


def _parse_entry(entry):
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


def _build_forecast(time_series):
    """Build a 10-day daily forecast from the timeSeries list."""
    by_date = defaultdict(list)
    for entry in time_series:
        valid_time = entry.get("validTime", "")
        if not valid_time:
            continue
        date = valid_time[:10]  # YYYY-MM-DD
        by_date[date].append(entry)

    forecast = []
    for date in sorted(by_date.keys())[:10]:
        entries = by_date[date]
        parsed = [_parse_entry(e) for e in entries]

        temps = [p["temperature"] for p in parsed if p["temperature"] is not None]
        winds = [p["wind_speed"] for p in parsed if p["wind_speed"] is not None]
        precips = [p["precipitation"] for p in parsed if p["precipitation"] is not None]

        # Pick entry closest to 12:00 UTC as representative for condition
        noon = date + "T12:00:00Z"
        rep = min(entries, key=lambda e: abs(e.get("validTime", "") > noon))
        rep_parsed = _parse_entry(rep)

        forecast.append({
            "date": date,
            "temp_min": round(min(temps), 1) if temps else None,
            "temp_max": round(max(temps), 1) if temps else None,
            "condition": rep_parsed["condition"],
            "precipitation": round(sum(precips) / len(precips), 2) if precips else 0.0,
            "wind_speed": round(sum(winds) / len(winds), 1) if winds else None,
        })

    return forecast


def main():
    parser = argparse.ArgumentParser(description="Fetch SMHI weather data")
    parser.add_argument("--lat", type=float, default=None, help="Latitude")
    parser.add_argument("--lon", type=float, default=None, help="Longitude")
    args = parser.parse_args()

    lat = args.lat if args.lat is not None else float(os.environ.get("SMHI_LAT", DEFAULT_LAT))
    lon = args.lon if args.lon is not None else float(os.environ.get("SMHI_LON", DEFAULT_LON))

    url = SMHI_API_URL.format(lat=lat, lon=lon)

    try:
        data = _fetch_url(url)
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

    time_series = data.get("timeSeries", [])
    if not time_series:
        print(json.dumps({"error": "No forecast data returned"}))
        sys.exit(1)

    current_raw = _parse_entry(time_series[0])
    current = {
        "temperature": current_raw["temperature"],
        "wind_speed": current_raw["wind_speed"],
        "wind_gust": current_raw["wind_gust"],
        "wind_direction": current_raw["wind_direction"],
        "humidity": current_raw["humidity"],
        "pressure": current_raw["pressure"],
        "condition": current_raw["condition"],
        "precipitation": current_raw["precipitation"],
        "visibility": current_raw["visibility"],
        "thunderstorm_probability": current_raw["thunderstorm_probability"],
    }

    forecast = _build_forecast(time_series[1:])

    result = {
        "location": {"lat": lat, "lon": lon},
        "current": current,
        "forecast": forecast,
    }

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
