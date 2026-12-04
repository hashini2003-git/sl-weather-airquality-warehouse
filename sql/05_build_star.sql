-- 1. dim_city: cities.json eke thiyena cities, clean data eken
INSERT INTO mart.dim_city (city_name)
SELECT DISTINCT city FROM clean.hourly_observations
ON CONFLICT (city_name) DO NOTHING;

UPDATE mart.dim_city SET
    district  = v.district,
    latitude  = v.lat,
    longitude = v.lon
FROM (VALUES
    ('Colombo', 'Colombo', 6.9271, 79.8612),
    ('Kandy',   'Kandy',   7.2906, 80.6337),
    ('Galle',   'Galle',   6.0535, 80.2210),
    ('Jaffna',  'Jaffna',  9.6615, 80.0255),
    ('Negombo', 'Gampaha', 7.2083, 79.8358)
) AS v(name, district, lat, lon)
WHERE mart.dim_city.city_name = v.name;

-- 2. dim_datetime: hour hama ekakatama row ekak
INSERT INTO mart.dim_datetime
    (datetime_key, full_ts, date, year, month, day, hour, weekday, is_weekend)
SELECT DISTINCT
    to_char(observed_at, 'YYYYMMDDHH24')::bigint,
    observed_at,
    observed_at::date,
    EXTRACT(YEAR FROM observed_at)::int,
    EXTRACT(MONTH FROM observed_at)::int,
    EXTRACT(DAY FROM observed_at)::int,
    EXTRACT(HOUR FROM observed_at)::int,
    trim(to_char(observed_at, 'Day')),
    EXTRACT(ISODOW FROM observed_at) >= 6
FROM clean.hourly_observations
ON CONFLICT (datetime_key) DO NOTHING;

-- 3. fact: numbers tika, keys ekka
INSERT INTO mart.fact_observations
    (city_key, datetime_key, temperature_c, humidity_pct, precipitation_mm,
     wind_speed_kmh, pm10, pm2_5, us_aqi)
SELECT
    c.city_key,
    d.datetime_key,
    o.temperature_c, o.humidity_pct, o.precipitation_mm,
    o.wind_speed_kmh, o.pm10, o.pm2_5, o.us_aqi
FROM clean.hourly_observations o
JOIN mart.dim_city c ON c.city_name = o.city
JOIN mart.dim_datetime d ON d.full_ts = o.observed_at
ON CONFLICT (city_key, datetime_key) DO UPDATE SET
    temperature_c    = EXCLUDED.temperature_c,
    humidity_pct     = EXCLUDED.humidity_pct,
    precipitation_mm = EXCLUDED.precipitation_mm,
    wind_speed_kmh   = EXCLUDED.wind_speed_kmh,
    pm10             = EXCLUDED.pm10,
    pm2_5            = EXCLUDED.pm2_5,
    us_aqi           = EXCLUDED.us_aqi;