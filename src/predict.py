# src/predict.py
import pandas as pd
import numpy as np
from datetime import timedelta
from src.train_prophet import load_model as load_prophet
import joblib
import os

SCALER_PATH = os.path.join(os.path.dirname(__file__), "../models/scaler.save")
LSTM_MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/lstm_model.h5")

def forecast_prophet(m, periods=30, freq='D'):
    future = m.make_future_dataframe(periods=periods, freq=freq)
    forecast = m.predict(future)
    result = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].rename(columns={'ds': 'date', 'yhat': 'pred'})
    return result

def forecast_lstm(df, lookback=30, horizon=1, steps=30):
    # Charge scaler + modèle
    import joblib
    from tensorflow.keras.models import load_model
    scaler = joblib.load(SCALER_PATH)
    model = load_model(LSTM_MODEL_PATH)
    values = scaler.transform(df[['sales']].values).flatten()

    preds = []
    seq = list(values[-lookback:])
    for _ in range(steps):
        x = np.array(seq[-lookback:]).reshape((1, lookback, 1))
        p = model.predict(x)
        preds.append(p.flatten()[0])
        seq.append(p.flatten()[0])
    preds = scaler.inverse_transform(np.array(preds).reshape(-1,1)).flatten()
    # create dates
    last_date = df['date'].max()
    dates = [last_date + timedelta(days=i+1) for i in range(len(preds))]
    return pd.DataFrame({'date': dates, 'pred': preds})
