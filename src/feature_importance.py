# Which features does the model use most?
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from xgboost import XGBRegressor

from features import load_model_data, split

df, features = load_model_data()
X_tr, X_te, y_tr, y_te = split(df, features)

bp = Path('reports/best_params.json')
params = json.load(open(bp)) if bp.exists() else dict(
    n_estimators=600, learning_rate=0.05, max_depth=6, subsample=0.8, colsample_bytree=0.8)
model = XGBRegressor(random_state=42, **params)
model.fit(X_tr, y_tr)

imp = pd.Series(model.feature_importances_, index=features).sort_values(ascending=False)
imp.round(4).to_csv('reports/feature_importance.csv', header=['importance'])
print(imp.head(10).round(3))

imp.head(15).sort_values().plot(kind='barh', figsize=(8, 6), title='Top 15 feature importances (XGBoost)')
plt.savefig('reports/figures/feature_importance.png', dpi=150, bbox_inches='tight')
plt.close()