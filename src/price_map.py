# Map-like scatter of listings coloured by price
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv('data/processed/listings_clean.csv')
cap = df['price'].quantile(0.95)

plt.figure(figsize=(8, 7))
sc = plt.scatter(df['longitude'], df['latitude'], c=df['price'].clip(upper=cap),
                 s=6, cmap='viridis', alpha=0.6)
plt.colorbar(sc, label='Nightly price (capped at 95th percentile)')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.title('Listings by location and price')
plt.savefig('reports/figures/price_map.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved reports/figures/price_map.png')