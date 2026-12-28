-- Join flagged hours into alerts. A gap of more than 6 hours starts a new one.
-- An alert is "real" if it overlaps a known failure window.
WITH marked AS (
    SELECT *,
        CASE WHEN hour_number - LAG(hour_number) OVER (ORDER BY hour_number) <= 6
             THEN 0 ELSE 1 END AS starts_new
    FROM flagged_hours
),
numbered AS (
    SELECT *, SUM(starts_new) OVER (ORDER BY hour_number) AS alert_id
    FROM marked
),
alerts AS (
    SELECT
        alert_id,
        MIN(hour_start)                      AS first_hour,
        DATETIME(MAX(hour_start), '+1 hour') AS end_time,
        COUNT(*)                             AS flagged_hours,
        ROUND(MIN(avg_temp), 1)              AS lowest_temp,
        ROUND(MAX(avg_temp), 1)              AS highest_temp
    FROM numbered
    GROUP BY alert_id
)
SELECT
    a.*,
    EXISTS (
        SELECT 1 FROM known_failures AS k
        WHERE a.first_hour < k.window_end AND a.end_time > k.window_start
    ) AS matches_known_failure
FROM alerts AS a
ORDER BY a.alert_id;
