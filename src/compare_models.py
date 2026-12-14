# Compare several models on the same train and test split
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import make_pipeline
from xgboost import XGBRegressor

from features import load_model_data, split

df, features = load_model_data()
X_tr, X_te, y_tr, y_te = split(df, features)
actual = np.expm1(y_te)

models = {
    'Linear Regression': make_pipeline(SimpleImputer(strategy='median'), LinearRegression()),
    'Random Forest': make_pipeline(SimpleImputer(strategy='median'),
                                   RandomForestRegressor(n_estimators=200, n_jobs=-1, random_state=42)),
    'XGBoost': XGBRegressor(n_estimators=600, learning_rate=0.05, max_depth=6,
                            subsample=0.8, colsample_bytree=0.8, random_state=42),
}

rows = []
for name, model in models.items():
    model.fit(X_tr, y_tr)
    pred = np.expm1(model.predict(X_te))
    rows.append({'model': name,
                 'MAE': round(mean_absolute_error(actual, pred), 1),
                 'R2': round(r2_score(actual, pred), 3)})
    print(rows[-1])

pd.DataFrame(rows).to_csv('reports/model_comparison.csv', index=False)
print('Saved reports/model_comparison.csv')