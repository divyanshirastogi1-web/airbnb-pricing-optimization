-- Business question: Which property types earn the highest prices and ratings?
SELECT
    property_type,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price,
    ROUND(AVG(review_scores_rating), 2) AS avg_rating
FROM listings
WHERE price IS NOT NULL
GROUP BY property_type
HAVING listings >= 20
ORDER BY avg_price DESC
LIMIT 15;