# One summary table per neighbourhood
import pandas as pd

df = pd.read_csv('data/processed/listings_scored.csv').dropna(subset=['occupancy_est'])
df['est_annual_revenue'] = df['price'] * df['occupancy_est'] * 365

out = (df.groupby('neighbourhood_cleansed')
         .agg(listings=('price', 'size'),
              median_price=('price', 'median'),
              avg_occupancy=('occupancy_est', 'mean'),
              avg_est_revenue=('est_annual_revenue', 'mean'),
              avg_rating=('review_scores_rating', 'mean'))
         .round(2))
out = out[out['listings'] >= 20].sort_values('avg_est_revenue', ascending=False)

out.to_csv('reports/neighbourhood_summary.csv')
print(out.head(10))