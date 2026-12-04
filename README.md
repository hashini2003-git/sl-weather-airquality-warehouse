# Sri Lanka Weather and Air Quality Warehouse

![CI](https://github.com/hashini2003-git/sl-weather-airquality-warehouse/actions/workflows/ci.yml/badge.svg)

An ETL pipeline and star-schema data warehouse that collects hourly weather and air quality data for five Sri Lankan cities from the free Open-Meteo APIs, stores it in PostgreSQL, and answers questions such as "which city has the worst air quality?".

**Stack:** Python, SQL, PostgreSQL, Docker, Apache Airflow, pytest, GitHub Actions

## Architecture

```mermaid
flowchart LR
    A[Open-Meteo Weather API] --> C[extract.py + retries]
    B[Open-Meteo Air Quality API] --> C
    C --> D[(raw schema: JSON as-is)]
    D -->|SQL| E[(clean schema: 1 row per city per hour)]
    E -->|SQL| F[(mart schema: star schema)]
```

## Data model (mart schema)

- **dim_city**: city_key, city_name, district, latitude, longitude
- **dim_datetime**: datetime_key, full_ts, date, year, month, day, hour, weekday, is_weekend
- **fact_observations**: temperature, humidity, precipitation, wind speed, PM10, PM2.5, US AQI

## Key design decisions

- **Raw layer:** API responses are stored unchanged (JSONB), so transformations can be rebuilt without calling the API again.
- **Idempotent builds:** `ON CONFLICT` upserts, so re-running never duplicates rows.
- **Retries:** API calls retry with backoff.
- **Backfill:** `python src/backfill.py 2026-11-01 2026-11-30` loads historical data.
- **Tests and CI:** pytest tests run on every push via GitHub Actions.

## How to run

```bash
docker compose up -d
python src/load_raw.py
python src/backfill.py 2026-11-01 2026-11-30
```

Then build the clean and mart layers with the SQL files in `sql/` (03 and 05).

## Example query

```sql
SELECT c.city_name, ROUND(AVG(f.us_aqi),1) AS avg_aqi
FROM mart.fact_observations f
JOIN mart.dim_city c ON c.city_key = f.city_key
GROUP BY c.city_name
ORDER BY avg_aqi DESC;
```
## Orchestration with Airflow

A daily Airflow DAG (`dags/weather_dag.py`) runs three separate tasks in order, with 2 retries per task:

`load_raw >> build_clean >> build_mart`

```bash
docker compose up -d --build
```

Airflow UI: `http://localhost:8082`

![Airflow DAG runs](docs/airflow_success.png)

## Roadmap

- [x] Raw, clean and star-schema layers
- [x] Backfill
- [x] Tests and CI
- [x] Airflow orchestration
- [ ] dbt models and tests
- [ ] Dashboard