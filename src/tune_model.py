# Tune XGBoost with a random search
import json

import numpy as np
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import RandomizedSearchCV
from xgboost import XGBRegressor

from features import load_model_data, split

df, features = load_model_data()
X_tr, X_te, y_tr, y_te = split(df, features)
actual = np.expm1(y_te)

params = {
    'n_estimators': [300, 600, 900],
    'max_depth': [4, 6, 8],
    'learning_rate': [0.03, 0.05, 0.1],
    'subsample': [0.7, 0.8, 1.0],
    'colsample_bytree': [0.6, 0.8, 1.0],
    'min_child_weight': [1, 3, 5],
}
search = RandomizedSearchCV(XGBRegressor(random_state=42), params, n_iter=20, cv=3,
                            scoring='neg_mean_absolute_error', random_state=42, verbose=1)
search.fit(X_tr, y_tr)

pred = np.expm1(search.best_estimator_.predict(X_te))
mae = mean_absolute_error(actual, pred)
r2 = r2_score(actual, pred)
print('Best params:', search.best_params_)
print(f'Tuned XGBoost: MAE={mae:.1f} R2={r2:.3f}')

json.dump(search.best_params_, open('reports/best_params.json', 'w'))
with open('reports/model_metrics.txt', 'a') as f:
    f.write(f'XGBoost tuned: MAE={mae:.1f} R2={r2:.3f}' + chr(10))