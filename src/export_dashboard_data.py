# Export clean tables for the dashboard
import sqlite3

import pandas as pd

df = pd.read_csv('data/processed/listings_scored.csv')
df['est_annual_revenue'] = df['price'] * df['occupancy_est'] * 365
cols = ['listing_id', 'neighbourhood_cleansed', 'room_type', 'price', 'predicted_price', 'occupancy_est',
        'est_annual_revenue', 'review_scores_rating', 'is_superhost', 'latitude', 'longitude']
df[cols].to_csv('data/processed/dashboard_listings.csv', index=False)

with sqlite3.connect('data/processed/airbnb.db') as conn:
    m = pd.read_sql('''SELECT SUBSTR(date, 1, 7) AS month,
                              100.0 * AVG(available = 'f') AS pct_unavailable
                       FROM calendar GROUP BY month ORDER BY month''', conn)
m.to_csv('data/processed/dashboard_monthly.csv', index=False)
print('Exported 2 CSVs')