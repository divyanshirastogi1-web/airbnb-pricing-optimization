"""Load Inside Airbnb CSVs into a SQLite database."""
import sqlite3
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
DB_PATH = Path("data/processed/airbnb.db")

LISTING_COLS = [
    "id", "name", "host_id", "host_is_superhost", "host_listings_count",
    "neighbourhood_cleansed", "latitude", "longitude", "property_type",
    "room_type", "accommodates", "bathrooms", "bathrooms_text", "bedrooms",
    "beds", "amenities", "price", "minimum_nights", "availability_365",
    "number_of_reviews", "review_scores_rating", "review_scores_cleanliness",
    "review_scores_location", "reviews_per_month",
]


def load_listings(conn):
    header = pd.read_csv(RAW / "listings.csv.gz", nrows=0).columns
    cols = [c for c in LISTING_COLS if c in header]
    df = pd.read_csv(RAW / "listings.csv.gz", usecols=cols)
    df = df.rename(columns={"id": "listing_id"})
    df.to_sql("listings", conn, if_exists="replace", index=False)
    print(f"listings: {len(df):,} rows")


def load_calendar(conn):
    first, total = True, 0
    header = pd.read_csv(RAW / "calendar.csv.gz", nrows=0).columns
    wanted = ["listing_id", "date", "available", "price", "minimum_nights"]
    cols = [c for c in wanted if c in header]
    for chunk in pd.read_csv(RAW / "calendar.csv.gz", usecols=cols, chunksize=500_000):
        chunk.to_sql("calendar", conn, if_exists="replace" if first else "append", index=False)
        first = False
        total += len(chunk)
    print(f"calendar: {total:,} rows")


def load_reviews(conn):
    first, total = True, 0
    cols = ["listing_id", "id", "date", "comments"]
    for chunk in pd.read_csv(RAW / "reviews.csv.gz", usecols=cols, chunksize=200_000):
        chunk = chunk.rename(columns={"id": "review_id"})
        chunk.to_sql("reviews", conn, if_exists="replace" if first else "append", index=False)
        first = False
        total += len(chunk)
        print(f"  reviews loaded so far: {total:,}")
    print(f"reviews: {total:,} rows")


def create_indexes(conn):
    conn.execute("CREATE INDEX IF NOT EXISTS idx_listings_id ON listings(listing_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_calendar_lid ON calendar(listing_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_calendar_date ON calendar(date)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_reviews_lid ON reviews(listing_id)")
    conn.commit()


if __name__ == "__main__":
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        load_listings(conn)
        load_calendar(conn)
        load_reviews(conn)
        create_indexes(conn)
    print("Done:", DB_PATH)
    