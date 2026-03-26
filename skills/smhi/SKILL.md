# SMHI Weather Skill

**Emoji:** 🌤
**Name:** `smhi`

## Description

Fetches current weather conditions and a 10-day forecast from SMHI (Swedish Meteorological and Hydrological Institute) for any location in Sweden. Uses the free SMHI Open Data API — no API key required.

## Requirements

- `python3`
- `requests` (`pip install requests`) — falls back to `urllib.request` if not available

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SMHI_LAT` | `59.33` | Observer latitude (default: Stockholm) |
| `SMHI_LON` | `18.07` | Observer longitude (default: Stockholm) |

## Usage

```
python3 skills/smhi/smhi.py [--lat LAT] [--lon LON]
```

Priority order: CLI args → env vars → Stockholm defaults.

## Output

Returns JSON with current weather and 10-day forecast.

```json
{
  "location": {"lat": 59.33, "lon": 18.07},
  "current": {
    "temperature": 5.3,
    "wind_speed": 6.6,
    "wind_gust": 10.2,
    "wind_direction": 270,
    "humidity": 82,
    "pressure": 1012,
    "condition": "Cloudy",
    "precipitation": 0.0,
    "visibility": 20.0,
    "thunderstorm_probability": 0
  },
  "forecast": [
    {
      "date": "2026-03-27",
      "temp_min": 3.0,
      "temp_max": 8.5,
      "condition": "Light rain",
      "precipitation": 0.5,
      "wind_speed": 7.0
    }
  ]
}
```

## Workflow

1. Run `smhi.py` with observer coordinates
2. Parse the JSON output
3. Format a human-readable summary

Example summary:
```
🌤 SMHI Weather for Stockholm (59.33°N, 18.07°E)

Now: 5.3°C, Cloudy, Wind 6.6 m/s (gusts 10.2 m/s), Humidity 82%, Pressure 1012 hPa

📅 10-Day Forecast:
  2026-03-27: Light rain, 3–9°C, Wind 7 m/s, Precip 0.5 mm/h
  2026-03-28: Partly cloudy, 2–7°C, Wind 5 m/s, Precip 0.0 mm/h
  ...
```
