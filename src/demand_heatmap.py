# Heatmap of unavailable nights by month and weekday
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

with sqlite3.connect('data/processed/airbnb.db') as conn:
    d = pd.read_sql('''SELECT CAST(strftime('%m', date) AS INTEGER) AS month,
                              CAST(strftime('%w', date) AS INTEGER) AS dow,
                              100.0 * AVG(available = 'f') AS pct_unavailable
                       FROM calendar GROUP BY month, dow''', conn)

pivot = d.pivot(index='dow', columns='month', values='pct_unavailable')
pivot.index = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
pivot = pivot.reindex(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
pivot.round(1).to_csv('reports/demand_heatmap.csv')

plt.figure(figsize=(11, 4))
sns.heatmap(pivot, annot=True, fmt='.0f', cmap='YlOrRd', cbar_kws={'label': 'percent nights unavailable'})
plt.title('Unavailable nights by month and weekday')
plt.xlabel('Month')
plt.ylabel('Weekday')
plt.savefig('reports/figures/demand_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print('Saved reports/figures/demand_heatmap.png')