from __future__ import annotations

from datetime import datetime

import pytest


def test_index_get(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Search City Weather" in response.data


def test_index_post_requires_city(client):
    response = client.post("/", data={"city": ""})
    assert response.status_code == 200
    assert b"Please enter a city name." in response.data


def test_index_post_success(monkeypatch: pytest.MonkeyPatch, client):
    mock_payload = {
        "success": True,
        "data": {
            "city": "Paris",
            "temperature_c": 18.6,
            "humidity": 50,
            "description": "Clear sky",
            "icon": "01d",
            "searched_at": datetime.utcnow(),
            "theme": "weather-card--sunny",
        },
        "error": None,
        "status_code": 200,
    }

    monkeypatch.setattr("app.routes.get_current_weather", lambda city: mock_payload)

    response = client.post("/", data={"city": "Paris"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Paris" in response.data
    assert b"saved successfully" in response.data


def test_index_post_failure(monkeypatch: pytest.MonkeyPatch, client):
    mock_payload = {
        "success": False,
        "error": "OpenWeatherMap error (404): city not found",
        "status_code": 404,
    }

    monkeypatch.setattr("app.routes.get_current_weather", lambda city: mock_payload)

    response = client.post("/", data={"city": "Nowhere"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"city not found" in response.data.lower()

