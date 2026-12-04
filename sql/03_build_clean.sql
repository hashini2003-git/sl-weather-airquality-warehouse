INSERT INTO clean.hourly_observations
    (city, observed_at, temperature_c, humidity_pct, precipitation_mm,
     wind_speed_kmh, pm10, pm2_5, us_aqi)
SELECT DISTINCT ON (w.city, t.time::timestamp)
    w.city,
    (t.time)::timestamp,
    (w.payload->'hourly'->'temperature_2m'->>(t.idx::int - 1))::numeric,
    (w.payload->'hourly'->'relative_humidity_2m'->>(t.idx::int - 1))::numeric,
    (w.payload->'hourly'->'precipitation'->>(t.idx::int - 1))::numeric,
    (w.payload->'hourly'->'wind_speed_10m'->>(t.idx::int - 1))::numeric,
    (a.payload->'hourly'->'pm10'->>(t.idx::int - 1))::numeric,
    (a.payload->'hourly'->'pm2_5'->>(t.idx::int - 1))::numeric,
    (a.payload->'hourly'->'us_aqi'->>(t.idx::int - 1))::numeric::int
FROM raw.weather w
JOIN raw.air_quality a
  ON a.city = w.city AND a.fetched_at = w.fetched_at
CROSS JOIN LATERAL
  jsonb_array_elements_text(w.payload->'hourly'->'time')
  WITH ORDINALITY AS t(time, idx)
ORDER BY w.city, t.time::timestamp, w.fetched_at DESC
ON CONFLICT (city, observed_at) DO UPDATE SET
    temperature_c    = EXCLUDED.temperature_c,
    humidity_pct     = EXCLUDED.humidity_pct,
    precipitation_mm = EXCLUDED.precipitation_mm,
    wind_speed_kmh   = EXCLUDED.wind_speed_kmh,
    pm10             = EXCLUDED.pm10,
    pm2_5            = EXCLUDED.pm2_5,
    us_aqi           = EXCLUDED.us_aqi;