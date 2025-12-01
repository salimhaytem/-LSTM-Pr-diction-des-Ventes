# src/data_ingest.py
import pandas as pd
from typing import Optional

def load_csv(path: str, date_col: str = "date", value_col: str = "sales") -> pd.DataFrame:
    df = pd.read_csv(path)
    # normalize column names
    df = df.rename(columns={date_col: "date", value_col: "sales"})
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)
    return df

def sample_usage():
    df = load_csv("../data/sales_sample.csv")
    print(df.head())

if __name__ == "__main__":
    sample_usage()
