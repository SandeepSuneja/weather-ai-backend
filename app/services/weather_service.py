import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

_CURRENT_FIELDS = (
    "temperature_2m,"
    "relative_humidity_2m,"
    "apparent_temperature,"
    "precipitation,"
    "weather_code,"
    "cloud_cover,"
    "wind_speed_10m,"
    "wind_direction_10m"
)


def _wmo_weather_description(code: int | None) -> str:
    """WMO Weather interpretation codes (WW) used by Open-Meteo."""
    if code is None:
        return "Unknown"
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snow fall",
        73: "Moderate snow fall",
        75: "Heavy snow fall",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return descriptions.get(code, f"Weather code {code}")


def get_weather(city: str):
    name = (city or "").strip()
    if not name:
        return {"error": "City name is required", "city_query": city}

    try:
        geo_resp = requests.get(
            GEOCODING_URL,
            params={"name": name, "count": 1, "language": "en", "format": "json"},
            timeout=15,
        )
        geo_resp.raise_for_status()
        geo = geo_resp.json()
    except requests.RequestException as exc:
        return {"error": f"Geocoding request failed: {exc}", "city_query": name}

    results = geo.get("results") or []
    if not results:
        return {"error": f"No location found for {name!r}", "city_query": name}

    loc = results[0]
    lat, lon = loc["latitude"], loc["longitude"]

    try:
        fc_resp = requests.get(
            FORECAST_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": _CURRENT_FIELDS,
                "timezone": "auto",
            },
            timeout=15,
        )
        fc_resp.raise_for_status()
        fc = fc_resp.json()
    except requests.RequestException as exc:
        return {"error": f"Weather forecast request failed: {exc}", "city_query": name}

    current = fc.get("current") or {}
    code = current.get("weather_code")

    return {
        "source": "open-meteo",
        "location": {
            "name": loc.get("name"),
            "country": loc.get("country"),
            "region": loc.get("admin1"),
            "latitude": lat,
            "longitude": lon,
            "timezone": fc.get("timezone"),
        },
        "current": {
            "time": current.get("time"),
            "temperature_c": current.get("temperature_2m"),
            "apparent_temperature_c": current.get("apparent_temperature"),
            "relative_humidity_percent": current.get("relative_humidity_2m"),
            "precipitation_mm": current.get("precipitation"),
            "cloud_cover_percent": current.get("cloud_cover"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "wind_direction_deg": current.get("wind_direction_10m"),
            "weather_code": code,
            "conditions": _wmo_weather_description(code),
        },
    }
