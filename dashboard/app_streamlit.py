# dashboard/app_streamlit.py
import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.data_ingest import load_csv
from src.preprocessing import preprocess_pipeline
from src.eda import plot_sales, seasonality_by_month
from src.train_prophet import train_prophet, save_model
from src.predict import forecast_prophet, forecast_lstm
import joblib

st.set_page_config(page_title="Smart Sales Predictor", layout="wide")

# Style sombre simple
st.markdown("""
    <style>
    .stApp { background-color: #f5f5f5; color: #111; }
    </style>
""", unsafe_allow_html=True)

st.title("📈 Smart Sales Predictor")
st.write("Upload ton historique de ventes (CSV : date, sales)")

uploaded_file = st.file_uploader("CSV", type=['csv'])
if uploaded_file:
    df = pd.read_csv(uploaded_file)
    df = df.rename(columns={df.columns[0]:'date', df.columns[1]:'sales'})
    df['date'] = pd.to_datetime(df['date'])
    df = preprocess_pipeline(df)

    st.subheader("Aperçu des données")
    st.dataframe(df.tail(10))

    st.subheader("Graphique des ventes")
    fig = plot_sales(df)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Saisonnalité par mois")
    st.plotly_chart(seasonality_by_month(df), use_container_width=True)

    st.markdown("---")
    st.subheader("Prévisions")

    method = st.radio("Méthode", ("Prophet", "LSTM"))
    periods = st.number_input("Périodes (jours) à prévoir", min_value=1, max_value=365, value=30)

    if st.button("Lancer la prédiction"):
        if method == "Prophet":
            # train quick (ou charger si déjà entraîné)
            m = train_prophet(df)
            forecast = forecast_prophet(m, periods=periods)
            st.write("Prévision (Prophet)")
            st.dataframe(forecast.tail(periods)[['date','pred']].astype({'date':'string'}))
            fig_forecast = plot_sales(pd.concat([df[['date','sales']].rename(columns={'sales':'y'}) , forecast[['date','pred']].rename(columns={'pred':'y'}) ], ignore_index=True))
            st.plotly_chart(fig_forecast, use_container_width=True)
        else:
            st.write("Entraînement LSTM (peut prendre du temps localement)...")
            from src.train_lstm import train_lstm
            model, history = train_lstm(df, lookback=30, epochs=20)
            res = forecast_lstm(df, lookback=30, steps=periods)
            st.write("Prévision (LSTM)")
            st.dataframe(res)
            st.line_chart(res.set_index('date')['pred'])
