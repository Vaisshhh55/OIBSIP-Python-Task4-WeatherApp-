"""Weather API client for OpenWeatherMap."""

from __future__ import annotations

import requests

from config import API_KEY, BASE_URL


class WeatherAPIError(Exception):
    """Raised for weather API issues."""


def get_weather(city: str) -> dict:
    """Fetch weather data for a city from OpenWeatherMap."""
    if not city or not city.strip():
        raise WeatherAPIError("City name cannot be empty.")

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.Timeout as exc:
        raise WeatherAPIError("Request timed out. Please try again.") from exc
    except requests.ConnectionError as exc:
        raise WeatherAPIError("No internet connection. Please check your network.") from exc
    except requests.RequestException as exc:
        raise WeatherAPIError("Weather service error. Please try again later.") from exc

    data = response.json()
    if data.get("cod") != 200:
        message = data.get("message", "Invalid city or API request.")
        if "Invalid API key" in message:
            raise WeatherAPIError("Invalid API key. Please check your configuration.")
        raise WeatherAPIError(message)

    return data
