-- Business question: Do superhosts earn higher prices and ratings?
SELECT
    host_is_superhost AS superhost,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL)), 2) AS avg_price,
    ROUND(AVG(review_scores_rating), 2) AS avg_rating,
    ROUND(AVG(number_of_reviews), 1) AS avg_reviews
FROM listings
WHERE price IS NOT NULL
GROUP BY host_is_superhost;
