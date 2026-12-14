# Shared helper: load cleaned data and build model features
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

BASE = ['neighbourhood_cleansed_code', 'room_type_code', 'property_type_code', 'accommodates',
        'bathrooms', 'bedrooms', 'beds', 'minimum_nights', 'number_of_reviews',
        'review_scores_rating', 'review_scores_cleanliness', 'review_scores_location',
        'reviews_per_month', 'host_listings_count', 'amenities_count', 'is_superhost',
        'dist_center_km', 'latitude', 'longitude']
SENT = ['avg_sentiment', 'kw_clean', 'kw_location', 'kw_noise', 'kw_host']


def load_model_data(use_sentiment=True):
    df = pd.read_csv('data/processed/listings_clean.csv')
    sent = Path('data/processed/listing_sentiment.csv')
    wanted = list(BASE)
    if use_sentiment and sent.exists():
        df = df.merge(pd.read_csv(sent), on='listing_id', how='left')
        wanted += SENT
    for c in ['neighbourhood_cleansed', 'room_type', 'property_type']:
        df[c + '_code'] = df[c].astype('category').cat.codes
    features = [c for c in wanted if c in df.columns]
    return df, features


def split(df, features):
    X, y = df[features], np.log1p(df['price'])
    return train_test_split(X, y, test_size=0.2, random_state=42)