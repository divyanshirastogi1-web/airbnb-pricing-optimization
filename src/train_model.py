# Baseline vs XGBoost, then explain with SHAP
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

df = pd.read_csv('data/processed/listings_clean.csv')
sent = Path('data/processed/listing_sentiment.csv')
use_sentiment = sent.exists()
if use_sentiment:
    df = df.merge(pd.read_csv(sent), on='listing_id', how='left')

for c in ['neighbourhood_cleansed', 'room_type', 'property_type']:
    df[c + '_code'] = df[c].astype('category').cat.codes

wanted = ['neighbourhood_cleansed_code', 'room_type_code', 'property_type_code', 'accommodates',
          'bathrooms', 'bedrooms', 'beds', 'minimum_nights', 'number_of_reviews',
          'review_scores_rating', 'review_scores_cleanliness', 'review_scores_location',
          'reviews_per_month', 'host_listings_count', 'amenities_count', 'is_superhost',
          'dist_center_km', 'latitude', 'longitude']
if use_sentiment:
    wanted += ['avg_sentiment', 'kw_clean', 'kw_location', 'kw_noise', 'kw_host']
features = [c for c in wanted if c in df.columns]

X, y = df[features], np.log1p(df['price'])
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

# baseline: median price of the same neighbourhood and room type
train, test = df.loc[X_tr.index], df.loc[X_te.index]
med = train.groupby(['neighbourhood_cleansed', 'room_type'])['price'].median()
overall = train['price'].median()
base_pred = test.apply(lambda r: med.get((r['neighbourhood_cleansed'], r['room_type']), overall), axis=1)

model = XGBRegressor(n_estimators=600, learning_rate=0.05, max_depth=6,
                     subsample=0.8, colsample_bytree=0.8, random_state=42)
model.fit(X_tr, y_tr)
pred = np.expm1(model.predict(X_te))
actual = test['price']


def report(name, p):
    mae = mean_absolute_error(actual, p)
    rmse = np.sqrt(mean_squared_error(actual, p))
    r2 = r2_score(actual, p)
    line = f'{name}: MAE={mae:.1f} RMSE={rmse:.1f} R2={r2:.3f}'
    print(line)
    return line


tag = 'with_sentiment' if use_sentiment else 'no_sentiment'
lines = [report('Baseline median', base_pred), report('XGBoost ' + tag, pred)]
with open('reports/model_metrics.txt', 'a') as f:
    f.writelines(l + chr(10) for l in lines)

# fair price for every listing (used in the simulation)
df['predicted_price'] = np.expm1(model.predict(df[features]))
df.to_csv('data/processed/listings_scored.csv', index=False)

# SHAP: which features drive price
sample = X_te.sample(min(2000, len(X_te)), random_state=42)
sv = shap.TreeExplainer(model).shap_values(sample)
shap.summary_plot(sv, sample, show=False)
plt.savefig('reports/figures/shap_summary_' + tag + '.png', dpi=150, bbox_inches='tight')
plt.close()
shap.summary_plot(sv, sample, plot_type='bar', show=False)
plt.savefig('reports/figures/shap_bar_' + tag + '.png', dpi=150, bbox_inches='tight')
plt.close()