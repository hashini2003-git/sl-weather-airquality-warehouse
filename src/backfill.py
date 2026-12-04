import json
import logging
import os
import sys

from sqlalchemy import create_engine, text

from extract import extract_air_quality_range, extract_weather_range, load_cities

log = logging.getLogger(__name__)

DB_URL = os.getenv(
    "DB_URL", "postgresql+psycopg2://weather:weather_pass@localhost:5433/sl_weather"
)


def backfill(start_date, end_date):
    engine = create_engine(DB_URL)
    cities = load_cities()
    with engine.begin() as conn:
        for city in cities:
            weather = extract_weather_range(city, start_date, end_date)
            air = extract_air_quality_range(city, start_date, end_date)
            conn.execute(
                text("INSERT INTO raw.weather (city, payload) VALUES (:city, CAST(:p AS JSONB))"),
                {"city": city["name"], "p": json.dumps(weather)},
            )
            conn.execute(
                text("INSERT INTO raw.air_quality (city, payload) VALUES (:city, CAST(:p AS JSONB))"),
                {"city": city["name"], "p": json.dumps(air)},
            )
            log.info("Backfilled %s: %s to %s", city["name"], start_date, end_date)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    start, end = sys.argv[1], sys.argv[2]
    backfill(start, end)
    log.info("Backfill finished")