"""Utilities for interacting with the OpenWeatherMap API."""

from __future__ import annotations

from typing import Any, Dict

import requests
from flask import current_app
from requests import RequestException

OPENWEATHER_ENDPOINT = "https://api.openweathermap.org/data/2.5/weather"


class WeatherAPIError(RuntimeError):
    """Raised when the OpenWeatherMap API call fails or returns invalid data."""


def get_current_weather(city: str) -> Dict[str, Any]:
    """Fetch current weather for a city and return a structured response.

    The response dictionary contains:
        - ``success`` (bool): Indicates whether the API request succeeded.
        - ``data`` (dict): Normalised weather information when successful.
        - ``error`` (str): Human-friendly error message when unsuccessful.
        - ``status_code`` (int | None): HTTP status code for diagnostics (errors only).

    Args:
        city: City name provided by the user.

    Returns:
        Dict[str, Any]: Structured result describing success or failure.
    """
    api_key = current_app.config.get("OPENWEATHER_API_KEY")
    if not api_key:
        return {
            "success": False,
            "error": (
                "OpenWeatherMap API key is not configured. "
                "Set OPENWEATHER_API_KEY in your environment."
            ),
            "status_code": None,
        }

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
    }

    timeout = current_app.config.get("REQUEST_TIMEOUT_SECONDS", 10)

    try:
        response = requests.get(OPENWEATHER_ENDPOINT, params=params, timeout=timeout)
    except RequestException:
        return {
            "success": False,
            "error": "Unable to reach the weather service. Try again later.",
            "status_code": None,
        }

    if response.status_code != requests.codes.ok:
        message = _extract_error_message(response)
        return {
            "success": False,
            "error": f"OpenWeatherMap error ({response.status_code}): {message}",
            "status_code": response.status_code,
        }

    try:
        payload = response.json()
    except ValueError:
        return {
            "success": False,
            "error": "Received invalid JSON from weather service.",
            "status_code": response.status_code,
        }

    try:
        normalised = _normalize_payload(payload, fallback_city=city)
    except WeatherAPIError as exc:
        return {"success": False, "error": str(exc), "status_code": response.status_code}

    return {
        "success": True,
        "data": normalised,
        "error": None,
        "status_code": response.status_code,
    }


def _extract_error_message(response: requests.Response) -> str:
    """Best-effort extraction of error message from API response."""
    try:
        data = response.json()
    except ValueError:
        return response.text or "Unknown error"

    return data.get("message") or data.get("error", "Unknown error")


def _normalize_payload(payload: Dict[str, Any], fallback_city: str) -> Dict[str, Any]:
    """Transform OpenWeatherMap payload into a dictionary for templates."""
    main = payload.get("main") or {}
    weather_items = payload.get("weather") or []
    weather_primary = weather_items[0] if weather_items else {}

    temperature = main.get("temp")
    humidity = main.get("humidity")

    if temperature is None or humidity is None or not weather_primary:
        raise WeatherAPIError("Weather data is incomplete; please try another city.")

    description = weather_primary.get("description", "").capitalize()
    icon_code = weather_primary.get("icon", "")

    return {
        "city": payload.get("name") or fallback_city.title(),
        "temperature_c": round(float(temperature), 1),
        "humidity": int(humidity),
        "description": description,
        "icon": icon_code,
        "theme": determine_theme(description, icon_code),
    }


def determine_theme(description: str | None, icon: str | None) -> str:
    """Map weather conditions to presentation theme classes."""
    desc = (description or "").lower()
    icon = (icon or "").lower()

    if icon.startswith("01") or "clear" in desc or "sun" in desc:
        return "weather-card--sunny"
    if icon.startswith(("09", "10")) or "rain" in desc or "drizzle" in desc:
        return "weather-card--rainy"
    if icon.startswith("11") or "storm" in desc or "thunder" in desc:
        return "weather-card--stormy"
    if icon.startswith("13") or "snow" in desc or "sleet" in desc:
        return "weather-card--snowy"
    if icon.startswith("50") or "fog" in desc or "mist" in desc or "haze" in desc:
        return "weather-card--foggy"
    if icon.startswith(("02", "03", "04")) or "cloud" in desc or "overcast" in desc:
        return "weather-card--cloudy"
    return "weather-card--default"


