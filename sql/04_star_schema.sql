CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS mart.dim_city (
    city_key    SERIAL PRIMARY KEY,
    city_name   TEXT UNIQUE NOT NULL,
    district    TEXT,
    latitude    NUMERIC(8,4),
    longitude   NUMERIC(8,4)
);

CREATE TABLE IF NOT EXISTS mart.dim_datetime (
    datetime_key  BIGINT PRIMARY KEY,      -- 2026120414
    full_ts       TIMESTAMP NOT NULL UNIQUE,
    date          DATE NOT NULL,
    year          INT,
    month         INT,
    day           INT,
    hour          INT,
    weekday       TEXT,
    is_weekend    BOOLEAN
);

CREATE TABLE IF NOT EXISTS mart.fact_observations (
    observation_id   SERIAL PRIMARY KEY,
    city_key         INT NOT NULL REFERENCES mart.dim_city(city_key),
    datetime_key     BIGINT NOT NULL REFERENCES mart.dim_datetime(datetime_key),
    temperature_c    NUMERIC(5,2),
    humidity_pct     NUMERIC(5,2),
    precipitation_mm NUMERIC(6,2),
    wind_speed_kmh   NUMERIC(6,2),
    pm10             NUMERIC(7,2),
    pm2_5            NUMERIC(7,2),
    us_aqi           INT,
    UNIQUE (city_key, datetime_key)
);