# Listings priced far below or above the model's fair price
import pandas as pd

df = pd.read_csv('data/processed/listings_scored.csv').dropna(subset=['predicted_price'])
if 'number_of_reviews' in df.columns:
    df = df[df['number_of_reviews'] >= 5]
df['gap_pct'] = (df['price'] / df['predicted_price'] - 1) * 100

wanted = ['listing_id', 'name', 'neighbourhood_cleansed', 'room_type',
          'price', 'predicted_price', 'gap_pct', 'occupancy_est']
cols = [c for c in wanted if c in df.columns]

under = df.sort_values('gap_pct').head(20)[cols].round(1)
over = df.sort_values('gap_pct', ascending=False).head(20)[cols].round(1)
under.to_csv('reports/underpriced_listings.csv', index=False)
over.to_csv('reports/overpriced_listings.csv', index=False)

print('Most underpriced:')
print(under.head(5))
print('Most overpriced:')
print(over.head(5))