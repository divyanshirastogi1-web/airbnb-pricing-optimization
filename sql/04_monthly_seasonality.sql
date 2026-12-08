-- Business question: How does availability (a demand signal) change month to month?

SELECT
    SUBSTR(date, 1, 7) AS month,
    COUNT(*) AS calendar_nights,
    ROUND(100.0 * AVG(CASE WHEN available = 't' THEN 1 ELSE 0 END), 1) AS pct_available,
    ROUND(100.0 * AVG(CASE WHEN available = 'f' THEN 1 ELSE 0 END), 1) AS pct_unavailable
FROM calendar
GROUP BY month
ORDER BY month;