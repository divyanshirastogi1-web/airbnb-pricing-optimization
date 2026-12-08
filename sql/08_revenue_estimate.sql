-- Business question: Which neighbourhoods have the highest estimated annual revenue per listing?
WITH booked AS (
    SELECT listing_id, SUM(CASE WHEN available = 'f' THEN 1 ELSE 0 END) AS booked_nights
    FROM calendar
    GROUP BY listing_id
)
SELECT
    l.neighbourhood_cleansed AS neighbourhood,
    COUNT(*) AS listings,
    ROUND(AVG(CAST(REPLACE(REPLACE(l.price, '$', ''), ',', '') AS REAL) * b.booked_nights), 0) AS est_revenue_per_listing
FROM listings l
JOIN booked b ON b.listing_id = l.listing_id
WHERE l.price IS NOT NULL
GROUP BY l.neighbourhood_cleansed
HAVING listings >= 20
ORDER BY est_revenue_per_listing DESC
LIMIT 15;