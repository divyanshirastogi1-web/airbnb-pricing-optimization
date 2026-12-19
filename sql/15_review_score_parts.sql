-- Business question: Do cleanliness and location scores relate to price?
SELECT
    CASE
        WHEN review_scores_cleanliness IS NULL THEN 'No score'
        WHEN review_scores_cleanliness < 4.5 THEN 'Below 4.5'
        WHEN review_scores_cleanliness < 4.8 THEN '4.5 to 4.79'
        ELSE '4.8 to 5.0'
    END AS cleanliness_band,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price,
    ROUND(AVG(review_scores_location), 2) AS avg_location_score
FROM listings
WHERE price IS NOT NULL
GROUP BY cleanliness_band
ORDER BY MIN(COALESCE(review_scores_cleanliness, -1));