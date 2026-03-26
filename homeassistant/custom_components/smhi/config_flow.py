"""Config flow for the SMHI Weather integration."""
from __future__ import annotations

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.core import HomeAssistant

from .const import CONF_LAT, CONF_LON, DEFAULT_LAT, DEFAULT_LON, DOMAIN, SMHI_API_URL


async def _validate_location(hass: HomeAssistant, lat: float, lon: float) -> None:
    """Test connection to SMHI API with given coordinates."""
    url = SMHI_API_URL.format(lat=lat, lon=lon)
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url) as r:
            r.raise_for_status()


class SmhiConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for SMHI Weather."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        default_lat = self.hass.config.latitude or DEFAULT_LAT
        default_lon = self.hass.config.longitude or DEFAULT_LON

        if user_input is not None:
            lat = user_input[CONF_LAT]
            lon = user_input[CONF_LON]

            unique_id = f"{lat}_{lon}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            try:
                await _validate_location(self.hass, lat, lon)
            except aiohttp.ClientError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=f"SMHI – {lat}/{lon}",
                    data={CONF_LAT: lat, CONF_LON: lon},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_LAT, default=default_lat): vol.Coerce(float),
                vol.Required(CONF_LON, default=default_lon): vol.Coerce(float),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
