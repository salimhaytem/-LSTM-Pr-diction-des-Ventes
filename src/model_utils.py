# src/model_utils.py
import joblib
import os
from typing import Any

def save_joblib(obj: Any, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    joblib.dump(obj, path)

def load_joblib(path: str):
    return joblib.load(path)
