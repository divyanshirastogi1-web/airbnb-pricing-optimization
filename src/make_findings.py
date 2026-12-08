# Write key findings automatically from the data
import sqlite3

import pandas as pd

df = pd.read_csv('data/processed/listings_clean.csv')
with sqlite3.connect('data/processed/airbnb.db') as conn:
    m = pd.read_sql('''SELECT SUBSTR(date, 1, 7) AS month,
                              100.0 * AVG(available = 'f') AS pct_unavailable
                       FROM calendar GROUP BY month ORDER BY month''', conn)

m = m.iloc[1:-1]  # first and last months are partial, so skip them
hood = df.groupby('neighbourhood_cleansed')['price'].agg(['median', 'count'])
hood = hood[hood['count'] >= 20].sort_values('median')
room = df.groupby('room_type')['price'].median().sort_values(ascending=False)
peak = m.loc[m['pct_unavailable'].idxmax()]
low = m.loc[m['pct_unavailable'].idxmin()]
sup = df.groupby('is_superhost')['price'].median()
corr = df['review_scores_rating'].corr(df['price'])

lines = [
    '# Key findings',
    '',
    f'- Median nightly price across {len(df):,} cleaned listings is {df["price"].median():.0f}.',
    f'- Most expensive neighbourhood (median price, 20+ listings): {hood.index[-1]} at {hood["median"].iloc[-1]:.0f}. '
    f'Cheapest: {hood.index[0]} at {hood["median"].iloc[0]:.0f}.',
    f'- Room type with the highest median price: {room.index[0]} ({room.iloc[0]:.0f}). '
    f'Lowest: {room.index[-1]} ({room.iloc[-1]:.0f}).',
    f'- Most unavailable month (busy or blocked): {peak["month"]} ({peak["pct_unavailable"]:.1f} percent of nights). '
    f'Least: {low["month"]} ({low["pct_unavailable"]:.1f} percent).',
    f'- Correlation between rating and price is {corr:.2f}. A value near 0 means rating alone explains little of the price.',
]
if 0 in sup.index and 1 in sup.index:
    lines.append(f'- Median price of superhosts is {sup[1]:.0f} vs {sup[0]:.0f} for other hosts.')

with open('reports/key_findings.md', 'w', encoding='utf-8') as f:
    f.write(chr(10).join(lines) + chr(10))
print(chr(10).join(lines))