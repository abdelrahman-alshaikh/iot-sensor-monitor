-- Turn 5-minute readings into one row per hour.
-- hour_number is a plain integer (hours since 1970), so "the previous
-- 168 hours" can be found by value even if some hours are missing.
DROP VIEW IF EXISTS hourly;

CREATE VIEW hourly AS
SELECT
    strftime('%Y-%m-%d %H:00:00', recorded_at)            AS hour_start,
    CAST(strftime('%s', recorded_at) AS INTEGER) / 3600   AS hour_number,
    AVG(temperature)                                      AS avg_temp,
    MIN(temperature)                                      AS min_temp,
    COUNT(*)                                              AS reading_count
FROM readings
GROUP BY hour_start, hour_number;
