-- Business question: Which neighbourhoods and room types command the highest prices?

SELECT
    neighbourhood_cleansed AS neighbourhood,
    room_type,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price
FROM listings
WHERE price IS NOT NULL
GROUP BY neighbourhood_cleansed, room_type
HAVING listings >= 10
ORDER BY avg_price DESC
LIMIT 20;
