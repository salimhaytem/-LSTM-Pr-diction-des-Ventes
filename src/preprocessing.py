# src/preprocessing.py
import pandas as pd
import numpy as np

def fill_missing_dates(df: pd.DataFrame, freq: str = "D") -> pd.DataFrame:
    # Assure une série continue de dates
    idx = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq=freq)
    df2 = df.set_index('date').reindex(idx).rename_axis('date').reset_index()
    return df2

def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # remplir NaNs par interpolation ou 0 selon le cas
    if df['sales'].isna().sum() > 0:
        df['sales'] = df['sales'].interpolate(method='time').fillna(method='bfill').fillna(0)
    # retirer outliers extrêmes (optionnel)
    q1 = df['sales'].quantile(0.01)
    q99 = df['sales'].quantile(0.99)
    df['sales'] = df['sales'].clip(lower=q1, upper=q99)
    return df

def preprocess_pipeline(df: pd.DataFrame, freq: str="D") -> pd.DataFrame:
    df = fill_missing_dates(df, freq=freq)
    df = clean_sales(df)
    return df
