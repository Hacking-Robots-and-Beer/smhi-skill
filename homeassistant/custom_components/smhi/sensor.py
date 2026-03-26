"""Sensor platform for the SMHI Weather integration."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_LAT, CONF_LON, DOMAIN
from .coordinator import SmhiCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: SmhiCoordinator = hass.data[DOMAIN][entry.entry_id]
    lat = entry.data[CONF_LAT]
    lon = entry.data[CONF_LON]

    device_info = DeviceInfo(
        identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
        name=f"SMHI – {lat}/{lon}",
        manufacturer="SMHI",
        model="Open Data Forecast",
    )

    async_add_entities(
        [
            SmhiSensor(coordinator, entry, device_info, "temperature", "Temperature",
                       "°C", "mdi:thermometer",
                       lambda d: d["current"]["temperature"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "wind_speed", "Wind Speed",
                       "m/s", "mdi:weather-windy",
                       lambda d: d["current"]["wind_speed"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "wind_gust", "Wind Gust",
                       "m/s", "mdi:weather-windy-variant",
                       lambda d: d["current"]["wind_gust"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "wind_direction", "Wind Direction",
                       "°", "mdi:compass",
                       lambda d: d["current"]["wind_direction"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "humidity", "Humidity",
                       "%", "mdi:water-percent",
                       lambda d: d["current"]["humidity"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "pressure", "Pressure",
                       "hPa", "mdi:gauge",
                       lambda d: d["current"]["pressure"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "condition", "Condition",
                       None, "mdi:weather-partly-cloudy",
                       lambda d: d["current"]["condition"]),
            SmhiSensor(coordinator, entry, device_info, "precipitation", "Precipitation",
                       "mm/h", "mdi:weather-rainy",
                       lambda d: d["current"]["precipitation"],
                       SensorStateClass.MEASUREMENT),
            SmhiSensor(coordinator, entry, device_info, "thunderstorm_probability",
                       "Thunderstorm Probability",
                       "%", "mdi:weather-lightning",
                       lambda d: d["current"]["thunderstorm_probability"],
                       SensorStateClass.MEASUREMENT),
            ForecastSensor(coordinator, entry, device_info),
        ]
    )


class SmhiSensor(CoordinatorEntity[SmhiCoordinator], SensorEntity):
    """A single SMHI weather sensor."""

    def __init__(
        self,
        coordinator: SmhiCoordinator,
        entry: ConfigEntry,
        device_info: DeviceInfo,
        key: str,
        name: str,
        unit: str | None,
        icon: str,
        value_fn,
        state_class: SensorStateClass | None = None,
    ) -> None:
        super().__init__(coordinator)
        self._value_fn = value_fn
        self._attr_name = name
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon
        self._attr_state_class = state_class
        self._attr_device_info = device_info

    @property
    def native_value(self):
        if self.coordinator.data is None:
            return None
        try:
            return self._value_fn(self.coordinator.data)
        except (KeyError, TypeError):
            return None


class ForecastSensor(CoordinatorEntity[SmhiCoordinator], SensorEntity):
    """Sensor exposing the 10-day forecast as attributes.

    State = number of forecast days available.
    Extra state attributes contain the full forecast list.
    """

    _attr_icon = "mdi:calendar-week"
    _attr_name = "Forecast"

    def __init__(
        self,
        coordinator: SmhiCoordinator,
        entry: ConfigEntry,
        device_info: DeviceInfo,
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_forecast"
        self._attr_device_info = device_info

    @property
    def native_value(self) -> int | None:
        if self.coordinator.data is None:
            return None
        return len(self.coordinator.data.get("forecast", []))

    @property
    def native_unit_of_measurement(self) -> str:
        return "days"

    @property
    def extra_state_attributes(self) -> dict:
        if self.coordinator.data is None:
            return {}
        return {"forecast": self.coordinator.data.get("forecast", [])}
