-- Business question: Which listings are priced far above their neighbourhood average?
WITH clean AS (
    SELECT listing_id, neighbourhood_cleansed AS neighbourhood, room_type,
           CAST(REPLACE(REPLACE(price, '$', ''), ',', '') AS REAL) AS price_num
    FROM listings
    WHERE price IS NOT NULL
)
SELECT
    listing_id, neighbourhood, room_type, price_num,
    RANK() OVER (PARTITION BY neighbourhood ORDER BY price_num DESC) AS price_rank_in_area,
    ROUND(AVG(price_num) OVER (PARTITION BY neighbourhood), 2) AS area_avg_price,
    ROUND(price_num - AVG(price_num) OVER (PARTITION BY neighbourhood), 2) AS diff_from_area_avg
FROM clean
ORDER BY diff_from_area_avg DESC
LIMIT 20;

-- Business question: How does unavailability change month over month?
WITH m AS (
    SELECT SUBSTR(date, 1, 7) AS month,
           100.0 * AVG(CASE WHEN available = 'f' THEN 1 ELSE 0 END) AS pct_unavailable
    FROM calendar
    GROUP BY month
)
SELECT month,
       ROUND(pct_unavailable, 1) AS pct_unavailable,
       ROUND(pct_unavailable - LAG(pct_unavailable) OVER (ORDER BY month), 1) AS change_vs_prev_month
FROM m
ORDER BY month;