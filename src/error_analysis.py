# Where does the model make the biggest mistakes?
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from xgboost import XGBRegressor

from features import load_model_data, split

df, features = load_model_data()
X_tr, X_te, y_tr, y_te = split(df, features)

bp = Path('reports/best_params.json')
params = json.load(open(bp)) if bp.exists() else dict(
    n_estimators=600, learning_rate=0.05, max_depth=6, subsample=0.8, colsample_bytree=0.8)
model = XGBRegressor(random_state=42, **params)
model.fit(X_tr, y_tr)

test = df.loc[X_te.index, ['neighbourhood_cleansed', 'room_type', 'price']].copy()
test['pred'] = np.expm1(model.predict(X_te))
test['abs_error'] = (test['pred'] - test['price']).abs()
test['pct_error'] = test['abs_error'] / test['price'] * 100

by_room = test.groupby('room_type').agg(
    listings=('price', 'size'), MAE=('abs_error', 'mean'), median_pct_error=('pct_error', 'median')).round(1)
by_hood = test.groupby('neighbourhood_cleansed').agg(
    listings=('price', 'size'), MAE=('abs_error', 'mean'), median_pct_error=('pct_error', 'median')).round(1)
by_hood = by_hood[by_hood['listings'] >= 30].sort_values('MAE', ascending=False).head(10)

print(by_room)
print(by_hood)
by_room.to_csv('reports/error_by_room_type.csv')
by_hood.to_csv('reports/error_by_neighbourhood.csv')

plt.figure(figsize=(6, 6))
plt.scatter(test['price'], test['pred'], s=6, alpha=0.4)
lim = test['price'].max()
plt.plot([0, lim], [0, lim], color='red')
plt.xlabel('Actual price')
plt.ylabel('Predicted price')
plt.title('Actual vs predicted price')
plt.savefig('reports/figures/actual_vs_predicted.png', dpi=150, bbox_inches='tight')
plt.close()