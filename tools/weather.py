import requests

from config import HTTP_TIMEOUT

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(city: str, days: int = 7) -> dict:
    """Daily forecast for a city. Returns a dict and never raises."""
    try:
        days = max(1, min(int(days), 16))
    except (TypeError, ValueError):
        days = 7

    try:
        geo = requests.get(GEO_URL, params={"name": city, "count": 1},
                           timeout=HTTP_TIMEOUT).json()
        results = geo.get("results")
        if not results:
            return {"error": f"Could not find a city named '{city}'."}
        place = results[0]

        data = requests.get(FORECAST_URL, params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "auto",
            "forecast_days": days,
        }, timeout=HTTP_TIMEOUT).json()["daily"]

        forecast = [
            {"date": d, "max_c": hi, "min_c": lo, "rain_mm": rain}
            for d, hi, lo, rain in zip(
                data["time"], data["temperature_2m_max"],
                data["temperature_2m_min"], data["precipitation_sum"])
        ]
        return {"city": place["name"], "country": place.get("country", ""),
                "forecast": forecast}
    except (requests.RequestException, KeyError, ValueError):
        return {"error": "The weather service is unavailable right now. Try again shortly."}