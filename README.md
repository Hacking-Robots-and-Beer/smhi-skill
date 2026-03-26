# smhi-skill

SMHI weather in two flavours:

| Type | Location | Use case |
|------|----------|----------|
| **OpenClaw skill** | `skills/smhi/` | Ask AI for current weather and forecast |
| **Home Assistant integration** | `homeassistant/custom_components/smhi/` | Sensors + automations |

Uses the free [SMHI Open Data API](https://opendata.smhi.se/apidocs/metfcst/) — no API key required.

---

## OpenClaw skill

### Requirements

- Python 3
- `requests` (optional, falls back to `urllib.request`): `pip install requests`

### Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SMHI_LAT` | `59.33` | Latitude (default: Stockholm) |
| `SMHI_LON` | `18.07` | Longitude (default: Stockholm) |

### Install

```bash
cp -r skills/smhi ~/.openclaw/skills/
```

### Usage

```bash
# Using env vars
export SMHI_LAT=59.33
export SMHI_LON=18.07
python3 skills/smhi/smhi.py

# Using CLI args
python3 skills/smhi/smhi.py --lat 57.70 --lon 11.97  # Gothenburg
```

### Output

JSON with `current` weather and up to 10-day `forecast`:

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

---

## Home Assistant integration

### Install

```bash
cp -r homeassistant/custom_components/smhi /path/to/homeassistant/config/custom_components/
```

Restart Home Assistant.

### Setup

1. **Settings** → **Devices & Services** → **Add Integration**
2. Search for **SMHI Weather**
3. Enter latitude and longitude (defaults to your HA location)
4. Sensors are created automatically

### Sensors

| Entity | Description | Unit |
|--------|-------------|------|
| `sensor.smhi_temperature` | Current temperature | °C |
| `sensor.smhi_wind_speed` | Wind speed | m/s |
| `sensor.smhi_wind_gust` | Wind gust speed | m/s |
| `sensor.smhi_wind_direction` | Wind direction | ° |
| `sensor.smhi_humidity` | Relative humidity | % |
| `sensor.smhi_pressure` | Air pressure | hPa |
| `sensor.smhi_condition` | Weather condition (text) | — |
| `sensor.smhi_precipitation` | Mean precipitation | mm/h |
| `sensor.smhi_thunderstorm_probability` | Thunderstorm probability | % |
| `sensor.smhi_forecast` | Forecast count + full 10-day list in attributes | days |

The `smhi_forecast` sensor's `extra_state_attributes.forecast` contains the full 10-day array, usable in automations and template sensors.

### Example automation

```yaml
automation:
  - alias: "Notify on heavy rain forecast"
    trigger:
      - platform: template
        value_template: >
          {% set forecast = state_attr('sensor.smhi_forecast', 'forecast') %}
          {% if forecast %}
            {{ forecast[0].condition in ['Heavy rain', 'Moderate rain'] }}
          {% else %}
            false
          {% endif %}
    action:
      - service: notify.mobile_app
        data:
          message: "Heavy rain expected tomorrow!"
```

### Update interval

Data is refreshed every **30 minutes**. SMHI updates their forecast model every few hours.
