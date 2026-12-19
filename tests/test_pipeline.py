# Basic tests for the cleaned data and the feature pipeline
import sys

import pandas as pd

sys.path.insert(0, 'src')
from features import load_model_data, split


def test_clean_data_has_positive_prices():
    df = pd.read_csv('data/processed/listings_clean.csv')
    assert len(df) > 1000
    assert (df['price'] > 0).all()


def test_features_do_not_leak_the_target():
    df, features = load_model_data()
    assert 'price' not in features
    assert 'predicted_price' not in features


def test_split_is_reproducible():
    df, features = load_model_data()
    first = split(df, features)[0].index
    second = split(df, features)[0].index
    assert list(first) == list(second)