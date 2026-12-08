-- Business question: Do better-rated listings charge higher prices?

SELECT
    CASE
        WHEN review_scores_rating IS NULL THEN 'No rating'
        WHEN review_scores_rating < 4.0 THEN 'Below 4.0'
        WHEN review_scores_rating < 4.5 THEN '4.0 to 4.49'
        WHEN review_scores_rating < 4.8 THEN '4.5 to 4.79'
        ELSE '4.8 to 5.0'
    END AS rating_band,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price,
    ROUND(AVG(number_of_reviews), 1) AS avg_reviews
FROM listings
WHERE price IS NOT NULL
GROUP BY rating_band
ORDER BY MIN(COALESCE(review_scores_rating, -1));
