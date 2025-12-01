# src/train_prophet.py
import pandas as pd
from prophet import Prophet
import joblib
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/prophet_model.pkl")

def train_prophet(df: pd.DataFrame, seasonality_mode='additive', yearly_seasonality=True):
    # Prophet attend des colonnes ds (date) et y (valeur)
    df_prophet = df[['date', 'sales']].rename(columns={'date': 'ds', 'sales': 'y'})
    m = Prophet(yearly_seasonality=yearly_seasonality, daily_seasonality=False, weekly_seasonality=True)
    m.fit(df_prophet)
    return m

def save_model(m, path=MODEL_PATH):
    joblib.dump(m, path)
    print(f"Prophet model saved to {path}")

def load_model(path=MODEL_PATH):
    return joblib.load(path)

if __name__ == "__main__":
    import sys
    sys.path.append("..")
    from src.data_ingest import load_csv
    from src.preprocessing import preprocess_pipeline
    df = load_csv("../data/sales_sample.csv")
    df = preprocess_pipeline(df)
    m = train_prophet(df)
    save_model(m)
