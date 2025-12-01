# src/eda.py
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

def plot_sales(df: pd.DataFrame):
    fig = px.line(df, x='date', y='sales', title='Ventes dans le temps')
    return fig

def seasonality_by_month(df: pd.DataFrame):
    df['month'] = df['date'].dt.month
    agg = df.groupby('month')['sales'].mean().reset_index()
    fig = px.bar(agg, x='month', y='sales', title='Moyenne des ventes par mois')
    return fig
