-- Business question: Is the data loaded correctly and what does it look like?

SELECT 'listings' AS tbl, COUNT(*) AS n FROM listings
UNION ALL SELECT 'calendar', COUNT(*) FROM calendar
UNION ALL SELECT 'reviews', COUNT(*) FROM reviews;

SELECT MIN(date) AS first_date, MAX(date) AS last_date FROM calendar;

SELECT COUNT(*) AS listings_without_calendar
FROM listings l
LEFT JOIN (SELECT DISTINCT listing_id FROM calendar) c USING (listing_id)
WHERE c.listing_id IS NULL;
