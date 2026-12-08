# Find the price change that maximises expected revenue
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

df = pd.read_csv('data/processed/listings_scored.csv').dropna(subset=['occupancy_est', 'predicted_price'])
df['log_ratio'] = np.log(df['price'] / df['predicted_price'])

# how occupancy moves when a listing is priced above or below its fair price
slope, intercept = np.polyfit(df['log_ratio'], df['occupancy_est'], 1)
print('slope from data:', round(slope, 3))
if slope > -0.05:
    print('Weak or positive link in data, using an assumed slope of -0.25')
    slope = -0.25
json.dump({'slope': float(slope)}, open('data/processed/elasticity.json', 'w'))

mults = np.round(np.arange(0.6, 1.41, 0.05), 2)


def revenue(price, occ, m):
    new_occ = np.clip(occ + slope * np.log(m), 0.02, 0.95)
    return price * m * new_occ * 365


# 1) all listings together
total = [revenue(df['price'], df['occupancy_est'], m).sum() for m in mults]
print('Best price multiplier for all listings together:', mults[int(np.argmax(total))])

# 2) one sample listing with a median price
pos = int((df['price'] - df['price'].median()).abs().argsort().iloc[0])
row = df.iloc[pos]
rev = [revenue(row['price'], row['occupancy_est'], m) for m in mults]
best = mults[int(np.argmax(rev))]
print('Sample listing price:', round(row['price'], 1), 'best multiplier:', best)

plt.plot(mults * row['price'], rev, marker='o')
plt.axvline(best * row['price'], color='red', linestyle='--', label='best price')
plt.xlabel('Nightly price')
plt.ylabel('Expected yearly revenue')
plt.title('Revenue vs price (sample listing)')
plt.legend()
plt.savefig('reports/figures/revenue_vs_price.png', dpi=150, bbox_inches='tight')
plt.close()