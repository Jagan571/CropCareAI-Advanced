"""Open-Meteo weather and geocoding; no API key for eligible non-commercial use."""
import json
import urllib.parse
import urllib.request
from django.core.cache import cache

def _get(url, params):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "CropCareAI/1.0"})
    with urllib.request.urlopen(req, timeout=6) as response:
        return json.load(response)

def search_places(query):
    data = _get("https://geocoding-api.open-meteo.com/v1/search",
                {"name": query, "count": 6, "language": "en", "format": "json"})
    return [{"name": ", ".join(str(x) for x in (r.get("name"), r.get("admin1"), r.get("country")) if x),
             "latitude": r["latitude"], "longitude": r["longitude"]}
            for r in data.get("results", []) if "latitude" in r and "longitude" in r]

def forecast(lat, lon):
    key = f"cc_weather_v1_{lat:.2f}_{lon:.2f}"
    data = cache.get(key)
    if data is None:
        data = _get("https://api.open-meteo.com/v1/forecast", {
            "latitude": lat, "longitude": lon, "timezone": "auto",
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "forecast_days": 7,
        })
        cache.set(key, data, 600)
    return data
