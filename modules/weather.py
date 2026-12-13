import requests

BASE_HEADERS = {"User-Agent": "AI-Smart-Agriculture-Streamlit/1.0"}


def get_weather(city: str):
    city = city.strip()
    if not city:
        raise ValueError("Enter a city or district name.")
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        headers=BASE_HEADERS,
        timeout=15,
    )
    geo.raise_for_status()
    results = geo.json().get("results") or []
    if not results:
        raise ValueError("Location not found. Try a nearby city or district.")
    place = results[0]
    forecast = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
            "daily": "precipitation_probability_max,precipitation_sum,temperature_2m_max,temperature_2m_min",
            "timezone": "auto",
            "forecast_days": 3,
        },
        headers=BASE_HEADERS,
        timeout=20,
    )
    forecast.raise_for_status()
    return place, forecast.json()
