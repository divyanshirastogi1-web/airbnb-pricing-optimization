-- Business question: How much of the price data is usable?

SELECT
    COUNT(*) AS listings,
    SUM(CASE WHEN price IS NULL THEN 1 ELSE 0 END) AS listings_without_price,
    ROUND(100.0 * SUM(CASE WHEN price IS NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_without_price
FROM listings;
