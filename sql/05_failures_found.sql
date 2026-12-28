-- For each known failure window: was any flagged hour inside it, and when first?
SELECT
    k.window_start,
    k.window_end,
    MIN(f.hour_start) AS first_flagged_hour
FROM known_failures AS k
LEFT JOIN flagged_hours AS f
       ON f.hour_start < k.window_end
      AND DATETIME(f.hour_start, '+1 hour') > k.window_start
GROUP BY k.window_start, k.window_end
ORDER BY k.window_start;
