-- Flag an hour when its average is more than :limit standard deviations away
-- from the average of the previous 7 days (168 hours).
-- Variance = average of squares - square of average. Comparing squared values
-- avoids needing a square root.
WITH history AS (
    SELECT
        hour_start,
        hour_number,
        avg_temp,
        COUNT(*)                 OVER previous_week AS hours_seen,
        AVG(avg_temp)            OVER previous_week AS normal_temp,
        AVG(avg_temp * avg_temp) OVER previous_week AS avg_square
    FROM hourly
    WINDOW previous_week AS (
        ORDER BY hour_number
        RANGE BETWEEN 168 PRECEDING AND 1 PRECEDING
    )
),
scored AS (
    SELECT *, avg_square - normal_temp * normal_temp AS variance
    FROM history
    WHERE hours_seen >= 160          -- wait for about a week of history
)
SELECT hour_start, hour_number, avg_temp, normal_temp
FROM scored
WHERE variance > 0
  AND (avg_temp - normal_temp) * (avg_temp - normal_temp)
      > :limit * :limit * variance
ORDER BY hour_number;
