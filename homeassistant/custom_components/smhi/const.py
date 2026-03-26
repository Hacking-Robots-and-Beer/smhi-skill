"""Constants for the SMHI Weather integration."""

DOMAIN = "smhi"
PLATFORMS = ["sensor"]

CONF_LAT = "lat"
CONF_LON = "lon"

DEFAULT_LAT = 59.33
DEFAULT_LON = 18.07

UPDATE_INTERVAL_MINUTES = 30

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
