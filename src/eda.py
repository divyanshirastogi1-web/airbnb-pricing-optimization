# Charts for the report
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

df = pd.read_csv('data/processed/listings_clean.csv')
FIG = 'reports/figures/'

plt.figure(figsize=(8, 4))
sns.histplot(df['price'], bins=50)
plt.title('Price distribution')
plt.savefig(FIG + 'price_distribution.png', dpi=150, bbox_inches='tight')
plt.close()

plt.figure(figsize=(8, 4))
sns.boxplot(data=df, x='room_type', y='price')
plt.xticks(rotation=20)
plt.title('Price by room type')
plt.savefig(FIG + 'price_by_room_type.png', dpi=150, bbox_inches='tight')
plt.close()

top = df.groupby('neighbourhood_cleansed')['price'].agg(['median', 'count'])
top = top[top['count'] >= 20].sort_values('median', ascending=False).head(15)
top['median'].plot(kind='barh', figsize=(8, 6), title='Top 15 neighbourhoods by median price')
plt.gca().invert_yaxis()
plt.savefig(FIG + 'top_neighbourhoods.png', dpi=150, bbox_inches='tight')
plt.close()

with sqlite3.connect('data/processed/airbnb.db') as conn:
    m = pd.read_sql('''SELECT SUBSTR(date, 1, 7) AS month,
                              100.0 * AVG(available = 'f') AS pct_unavailable
                       FROM calendar GROUP BY month ORDER BY month''', conn)
m.plot(x='month', y='pct_unavailable', marker='o', figsize=(9, 4), title='Unavailable nights by month (%)')
plt.xticks(rotation=45)
plt.savefig(FIG + 'seasonality.png', dpi=150, bbox_inches='tight')
plt.close()

df['rating_band'] = pd.cut(df['review_scores_rating'], [0, 4, 4.5, 4.8, 5.01])
df.groupby('rating_band', observed=True)['price'].mean().plot(kind='bar', title='Average price by rating band')
plt.savefig(FIG + 'rating_vs_price.png', dpi=150, bbox_inches='tight')
plt.close()
print('Charts saved in reports/figures')