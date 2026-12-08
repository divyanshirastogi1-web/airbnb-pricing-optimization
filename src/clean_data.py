# Clean listings and build one model-ready table
import json
import sqlite3

import numpy as np
import pandas as pd

DB = 'data/processed/airbnb.db'

with sqlite3.connect(DB) as conn:
    df = pd.read_sql('SELECT * FROM listings', conn)
    occ = pd.read_sql('''SELECT listing_id, 1.0 - AVG(available = 't') AS occupancy_est
                         FROM calendar GROUP BY listing_id''', conn)

df = df.merge(occ, on='listing_id', how='left')

# price: '$1,200.00' becomes 1200.0
df['price'] = pd.to_numeric(df['price'].astype(str).str.replace('[$,]', '', regex=True), errors='coerce')
df = df[df['price'] > 0]
df = df[df['price'] <= df['price'].quantile(0.99)]

# bathrooms: fill from text like '1.5 baths'
txt = df['bathrooms_text'].astype(str).str.extract('([0-9]+[.]?[0-9]*)')[0].astype(float)
df['bathrooms'] = df['bathrooms'].fillna(txt)
for c in ['bedrooms', 'beds', 'bathrooms']:
    df[c] = df[c].fillna(df[c].median())

df['is_superhost'] = (df['host_is_superhost'] == 't').astype(int)


def count_amenities(s):
    try:
        return len(json.loads(s))
    except Exception:
        return 0


df['amenities_count'] = df['amenities'].map(count_amenities)

# distance from the city centre (median lat/lon) in km
lat0, lon0 = df['latitude'].median(), df['longitude'].median()
dx = (df['longitude'] - lon0) * 111 * np.cos(np.radians(lat0))
dy = (df['latitude'] - lat0) * 111
df['dist_center_km'] = np.sqrt(dx ** 2 + dy ** 2)

df.to_csv('data/processed/listings_clean.csv', index=False)
print(df.shape)
print(df['price'].describe())