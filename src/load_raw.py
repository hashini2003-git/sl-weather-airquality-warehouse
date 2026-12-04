import json
import logging
import os

from sqlalchemy import create_engine, text

from extract import extract_air_quality, extract_weather, load_cities

log = logging.getLogger(__name__)

DB_URL = os.getenv(
    "DB_URL", "postgresql+psycopg2://weather:weather_pass@localhost:5433/sl_weather"
)


def load_raw():
    engine = create_engine(DB_URL)
    cities = load_cities()
    with engine.begin() as conn:
        for city in cities:
            weather = extract_weather(city)
            air = extract_air_quality(city)
            conn.execute(
                text("INSERT INTO raw.weather (city, payload) VALUES (:city, CAST(:payload AS JSONB))"),
                {"city": city["name"], "payload": json.dumps(weather)},
            )
            conn.execute(
                text("INSERT INTO raw.air_quality (city, payload) VALUES (:city, CAST(:payload AS JSONB))"),
                {"city": city["name"], "payload": json.dumps(air)},
            )
            log.info("Saved raw data for %s", city["name"])
    return len(cities)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    n = load_raw()
    log.info("Raw load finished: %d cities", n)