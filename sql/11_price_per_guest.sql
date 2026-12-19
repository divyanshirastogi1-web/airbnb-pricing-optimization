-- Business question: Which room types give the best value per guest?
SELECT
    room_type,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL) / accommodates), 2) AS avg_price_per_guest
FROM listings
WHERE price IS NOT NULL AND accommodates > 0
GROUP BY room_type
ORDER BY avg_price_per_guest DESC;