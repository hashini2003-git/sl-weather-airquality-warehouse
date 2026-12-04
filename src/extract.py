import json
import logging
import time
from pathlib import Path

import requests

log = logging.getLogger(__name__)

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
CITIES_FILE = Path(__file__).resolve().parent.parent / "config" / "cities.json"


def load_cities():
    """config/cities.json eken cities list eka read karanawa."""
    with open(CITIES_FILE, encoding="utf-8") as f:
        return json.load(f)


def fetch_json(url, params, retries=3, backoff=2):
    """API eka call karanawa. Fail unoth poddak inna aye try karanawa."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            log.warning("Attempt %d/%d failed: %s", attempt, retries, exc)
            if attempt == retries:
                raise
            time.sleep(backoff * attempt)


def extract_weather(city):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "Asia/Colombo",
        "forecast_days": 1,
    }
    return fetch_json(WEATHER_URL, params)


def extract_air_quality(city):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": "pm10,pm2_5,us_aqi",
        "timezone": "Asia/Colombo",
        "forecast_days": 1,
    }
    return fetch_json(AIR_URL, params)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    for city in load_cities():
        weather = extract_weather(city)
        air = extract_air_quality(city)
        log.info(
            "%s: %d weather hours, %d air-quality hours",
            city["name"],
            len(weather["hourly"]["time"]),
            len(air["hourly"]["time"]),
        )

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"


def extract_weather_range(city, start_date, end_date):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "Asia/Colombo",
    }
    return fetch_json(ARCHIVE_URL, params)


def extract_air_quality_range(city, start_date, end_date):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "pm10,pm2_5,us_aqi",
        "timezone": "Asia/Colombo",
    }
    return fetch_json(AIR_URL, params)