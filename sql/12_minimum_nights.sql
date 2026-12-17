-- Business question: Do longer minimum stays change price and availability?
SELECT
    CASE
        WHEN minimum_nights IS NULL THEN 'Unknown'
        WHEN minimum_nights = 1 THEN '1 night'
        WHEN minimum_nights <= 3 THEN '2 to 3 nights'
        WHEN minimum_nights <= 7 THEN '4 to 7 nights'
        WHEN minimum_nights <= 29 THEN '8 to 29 nights'
        ELSE '30 or more nights'
    END AS min_stay,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price,
    ROUND(AVG(availability_365), 0) AS avg_available_days
FROM listings
WHERE price IS NOT NULL
GROUP BY min_stay
ORDER BY MIN(minimum_nights);