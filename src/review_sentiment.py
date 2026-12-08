# Sentiment and keyword mentions per listing from reviews
import sqlite3

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

an = SentimentIntensityAnalyzer()
KW = {'kw_clean': 'clean', 'kw_location': 'location', 'kw_noise': 'noise|noisy|loud', 'kw_host': 'host'}
parts = []
with sqlite3.connect('data/processed/airbnb.db') as conn:
    for chunk in pd.read_sql('SELECT listing_id, comments FROM reviews', conn, chunksize=100000):
        text = chunk['comments'].fillna('').astype(str)
        chunk['sentiment'] = text.map(lambda t: an.polarity_scores(t)['compound'])
        low = text.str.lower()
        for name, pat in KW.items():
            chunk[name] = low.str.contains(pat).astype(int)
        parts.append(chunk.drop(columns='comments'))
        print('chunks done:', len(parts))

allr = pd.concat(parts)
out = allr.groupby('listing_id').mean().reset_index().rename(columns={'sentiment': 'avg_sentiment'})
out.to_csv('data/processed/listing_sentiment.csv', index=False)
print(out.shape)