CREATE SCHEMA IF NOT EXISTS clean;

CREATE TABLE IF NOT EXISTS clean.hourly_observations (
    city            TEXT        NOT NULL,
    observed_at     TIMESTAMP   NOT NULL,
    temperature_c   NUMERIC(5,2),
    humidity_pct    NUMERIC(5,2),
    precipitation_mm NUMERIC(6,2),
    wind_speed_kmh  NUMERIC(6,2),
    pm10            NUMERIC(7,2),
    pm2_5           NUMERIC(7,2),
    us_aqi          INT,
    PRIMARY KEY (city, observed_at)
);