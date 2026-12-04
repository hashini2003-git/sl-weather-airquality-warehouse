import logging
import os
from pathlib import Path

from sqlalchemy import create_engine

from load_raw import load_raw

log = logging.getLogger(__name__)

DB_URL = os.getenv(
    "DB_URL", "postgresql+psycopg2://weather:weather_pass@localhost:5433/sl_weather"
)
SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def run_sql_file(filename):
    """sql folder eke file ekak read karala database eke run karanawa."""
    sql = (SQL_DIR / filename).read_text(encoding="utf-8")
    engine = create_engine(DB_URL)
    with engine.begin() as conn:
        conn.exec_driver_sql(sql)
    log.info("Ran %s", filename)


def run_load_raw():
    return load_raw()


def build_clean():
    run_sql_file("03_build_clean.sql")


def build_mart():
    run_sql_file("05_build_star.sql")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run_load_raw()
    build_clean()
    build_mart()
    log.info("Pipeline finished")