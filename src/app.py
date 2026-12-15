# Streamlit app: estimate a fair nightly price
import numpy as np
import pandas as pd
import streamlit as st
from xgboost import XGBRegressor

from features import load_model_data

st.title('Airbnb price estimator')


@st.cache_resource
def train():
    df, features = load_model_data(use_sentiment=False)
    model = XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=6,
                         subsample=0.8, colsample_bytree=0.8, random_state=42)
    model.fit(df[features], np.log1p(df['price']))
    return df, features, model


df, features, model = train()

hood = st.sidebar.selectbox('Neighbourhood', sorted(df['neighbourhood_cleansed'].unique()))
room = st.sidebar.selectbox('Room type', sorted(df['room_type'].unique()))
guests = st.sidebar.slider('Guests', 1, 16, 2)
bedrooms = st.sidebar.slider('Bedrooms', 0, 8, 1)
baths = st.sidebar.slider('Bathrooms', 0.5, 5.0, 1.0, 0.5)
amenities = st.sidebar.slider('Amenities', 0, 100, 30)
superhost = st.sidebar.checkbox('Superhost')

sub = df[df['neighbourhood_cleansed'] == hood]
row = df[features].median()
row['neighbourhood_cleansed_code'] = sub['neighbourhood_cleansed_code'].iloc[0]
row['room_type_code'] = df.loc[df['room_type'] == room, 'room_type_code'].iloc[0]
row['property_type_code'] = df['property_type_code'].mode()[0]
for col in ['latitude', 'longitude', 'dist_center_km']:
    row[col] = sub[col].median()
row['accommodates'] = guests
row['bedrooms'] = bedrooms
row['beds'] = max(bedrooms, 1)
row['bathrooms'] = baths
row['amenities_count'] = amenities
row['is_superhost'] = int(superhost)

pred = float(np.expm1(model.predict(pd.DataFrame([row])[features]))[0])
st.metric('Estimated fair nightly price', f'{pred:,.0f}')

peers = sub[sub['room_type'] == room]['price']
if len(peers) >= 5:
    st.write(f'Median price of {len(peers)} similar listings in {hood}: {peers.median():,.0f}')
st.caption('Estimate based on this dataset only.')