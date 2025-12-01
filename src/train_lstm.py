# src/train_lstm.py
import numpy as np
import pandas as pd
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from sklearn.preprocessing import MinMaxScaler
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/lstm_model.h5")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "../models/scaler.save")

def create_sequences(values, lookback=30, horizon=1):
    X, y = [], []
    for i in range(len(values) - lookback - horizon + 1):
        X.append(values[i:(i+lookback)])
        y.append(values[(i+lookback):(i+lookback+horizon)])
    X = np.array(X)
    y = np.array(y)
    return X, y

def build_lstm_model(input_shape, units=64):
    model = Sequential()
    model.add(LSTM(units, input_shape=input_shape, return_sequences=False))
    model.add(Dropout(0.2))
    model.add(Dense(1))
    model.compile(optimizer='adam', loss='mse', metrics=['mae'])
    return model

def train_lstm(df, lookback=30, horizon=1, epochs=50, batch_size=32):
    # df must avoir 'sales' et 'date'
    scaler = MinMaxScaler()
    values = scaler.fit_transform(df[['sales']].values)
    import joblib
    joblib.dump(scaler, SCALER_PATH)

    X, y = create_sequences(values.flatten(), lookback=lookback, horizon=horizon)
    X = X.reshape((X.shape[0], X.shape[1], 1))
    y = y.reshape((y.shape[0], horizon))

    model = build_lstm_model(input_shape=(lookback, 1))
    callbacks = [
        EarlyStopping(monitor='val_loss', patience=8, restore_best_weights=True),
        ModelCheckpoint(MODEL_PATH, save_best_only=True, monitor='val_loss')
    ]
    history = model.fit(X, y, epochs=epochs, batch_size=batch_size, validation_split=0.15, callbacks=callbacks, verbose=2)
    model.save(MODEL_PATH)
    print(f"LSTM model saved to {MODEL_PATH}")
    return model, history

if __name__ == "__main__":
    import sys
    sys.path.append("..")
    from src.data_ingest import load_csv
    from src.preprocessing import preprocess_pipeline
    df = load_csv("../data/sales_sample.csv")
    df = preprocess_pipeline(df)
    model, history = train_lstm(df, lookback=30, horizon=1, epochs=20)
