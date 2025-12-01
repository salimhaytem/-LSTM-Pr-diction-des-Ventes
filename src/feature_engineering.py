# src/feature_engineering.py
import pandas as pd
import numpy as np
from pandas.tseries.holiday import USFederalHolidayCalendar as calendar  # adapte selon pays

def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['weekday'] = df['date'].dt.weekday
    df['is_weekend'] = df['weekday'].isin([5,6]).astype(int)
    df['year'] = df['date'].dt.year
    return df

def add_holidays_feature(df: pd.DataFrame, country_calendar=calendar()) -> pd.DataFrame:
    cal = country_calendar
    holidays = cal.holidays(start=df['date'].min(), end=df['date'].max())
    df['is_holiday'] = df['date'].isin(holidays).astype(int)
    return df

def create_lag_features(df: pd.DataFrame, lags=[1,7,14,30]) -> pd.DataFrame:
    df = df.copy()
    for lag in lags:
        df[f'lag_{lag}'] = df['sales'].shift(lag)
    # rolling features
    df['rolling_mean_7'] = df['sales'].rolling(7).mean()
    df['rolling_std_7'] = df['sales'].rolling(7).std().fillna(0)
    df = df.dropna().reset_index(drop=True)
    return df
