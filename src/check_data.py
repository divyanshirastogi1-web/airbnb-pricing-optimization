# Basic data quality checks on the loaded database
import sqlite3

import pandas as pd

conn = sqlite3.connect('data/processed/airbnb.db')
listings = pd.read_sql('SELECT * FROM listings', conn)
n_cal = pd.read_sql('SELECT COUNT(*) AS n FROM calendar', conn)['n'][0]
no_cal = pd.read_sql('''SELECT COUNT(*) AS n FROM listings l
                        LEFT JOIN (SELECT DISTINCT listing_id FROM calendar) c USING (listing_id)
                        WHERE c.listing_id IS NULL''', conn)['n'][0]
conn.close()

price = pd.to_numeric(listings['price'].astype(str).str.replace('[$,]', '', regex=True), errors='coerce')
checks = [
    ('listing_id is unique', listings['listing_id'].is_unique),
    ('listings table is not empty', len(listings) > 0),
    ('calendar table is not empty', n_cal > 0),
    ('every listing has calendar rows', no_cal == 0),
    ('at least 90 percent of listings have a price', price.notna().mean() >= 0.90),
    ('no negative prices', (price.dropna() >= 0).all()),
    ('latitude is in a valid range', listings['latitude'].between(-90, 90).all()),
    ('longitude is in a valid range', listings['longitude'].between(-180, 180).all()),
]

failed = 0
for name, ok in checks:
    print('PASS' if ok else 'FAIL', '-', name)
    failed += 0 if ok else 1
print(f'{len(checks) - failed} of {len(checks)} checks passed')
raise SystemExit(1 if failed else 0)