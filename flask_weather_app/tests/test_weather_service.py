from __future__ import annotations

import responses

from app.weather import OPENWEATHER_ENDPOINT, get_current_weather


@responses.activate
def test_get_current_weather_success(app):
    sample_payload = {
        "name": "London",
        "main": {"temp": 12.34, "humidity": 70},
        "weather": [{"description": "clear sky", "icon": "01d"}],
    }

    responses.add(
        responses.GET,
        OPENWEATHER_ENDPOINT,
        json=sample_payload,
        status=200,
    )

    with app.app_context():
        result = get_current_weather("London")

    assert result["success"] is True
    assert result["data"]["city"] == "London"
    assert result["data"]["temperature_c"] == round(12.34, 1)
    assert result["data"]["humidity"] == 70
    assert result["data"]["description"] == "Clear sky"
    assert result["data"]["theme"] == "weather-card--sunny"


@responses.activate
def test_get_current_weather_city_not_found(app):
    responses.add(
        responses.GET,
        OPENWEATHER_ENDPOINT,
        json={"cod": "404", "message": "city not found"},
        status=404,
    )

    with app.app_context():
        result = get_current_weather("Atlantis")

    assert result["success"] is False
    assert "city not found" in result["error"].lower()
    assert result["status_code"] == 404


def test_get_current_weather_missing_api_key(app):
    with app.app_context():
        app.config["OPENWEATHER_API_KEY"] = ""
        result = get_current_weather("Delhi")

    assert result["success"] is False
    assert "api key" in result["error"].lower()
    assert result["status_code"] is None

