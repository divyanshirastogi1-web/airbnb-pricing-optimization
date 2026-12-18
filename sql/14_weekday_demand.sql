-- Business question: Which days of the week are busiest (a hint for weekend pricing)?
SELECT
    CASE CAST(strftime('%w', date) AS INTEGER)
        WHEN 0 THEN '7 Sunday'
        WHEN 1 THEN '1 Monday'
        WHEN 2 THEN '2 Tuesday'
        WHEN 3 THEN '3 Wednesday'
        WHEN 4 THEN '4 Thursday'
        WHEN 5 THEN '5 Friday'
        ELSE '6 Saturday'
    END AS weekday,
    COUNT(*) AS nights,
    ROUND(100.0 * AVG(CASE WHEN available = 'f' THEN 1 ELSE 0 END), 1) AS pct_unavailable
FROM calendar
GROUP BY weekday
ORDER BY weekday;