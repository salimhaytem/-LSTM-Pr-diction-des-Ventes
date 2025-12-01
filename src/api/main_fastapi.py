# src/api/main_fastapi.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import pandas as pd
from io import BytesIO
import uvicorn
import os
import sys
import json
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))
from src.data_ingest import load_csv
from src.preprocessing import preprocess_pipeline
from src.train_prophet import load_model as load_prophet
from src.predict import forecast_prophet, forecast_lstm
from src.eda import plot_sales, seasonality_by_month

app = FastAPI(title="Smart Sales Predictor API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for web dashboard
dashboard_path = os.path.join(os.path.dirname(__file__), '../../dashboard/web')
if os.path.exists(dashboard_path):
    app.mount("/dashboard", StaticFiles(directory=dashboard_path, html=True), name="dashboard")

# Mount data directory as static files
data_path = os.path.join(os.path.dirname(__file__), '../../data')
if os.path.exists(data_path):
    app.mount("/data_static", StaticFiles(directory=data_path), name="data_static")

@app.get("/")
async def root():
    return {"message": "Smart Sales Predictor API", "docs": "/docs"}

@app.get("/data/list")
async def list_data_files():
    """List available CSV files in data directory"""
    try:
        data_dir = os.path.join(os.path.dirname(__file__), '../../data')
        if not os.path.exists(data_dir):
            return JSONResponse({'success': False, 'error': 'Data directory not found'})
        
        files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
        return JSONResponse({
            'success': True,
            'files': files
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.get("/data/load")
async def load_existing_data(filename: str = 'sales_sample.csv'):
    """Load data from existing CSV file in data directory"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), '../../data', filename)
        
        if not os.path.exists(data_path):
            return JSONResponse({'success': False, 'error': f'File {filename} not found'}, status_code=404)
        
        # Read CSV
        df = pd.read_csv(data_path, sep=';')
        
        # Check if it has the expected columns
        if 'date' in df.columns and 'revenue' in df.columns:
            # Aggregate by date for sales analysis
            df['date'] = pd.to_datetime(df['date'])
            df_agg = df.groupby('date')['revenue'].sum().reset_index()
            df_agg.columns = ['date', 'sales']
        elif 'date' in df.columns and 'sales' in df.columns:
            df_agg = df[['date', 'sales']].copy()
            df_agg['date'] = pd.to_datetime(df_agg['date'])
        else:
            # Try to use first two columns
            df_agg = df.iloc[:, [0, 1]].copy()
            df_agg.columns = ['date', 'sales']
            df_agg['date'] = pd.to_datetime(df_agg['date'])
        
        # Preprocess
        df_agg = preprocess_pipeline(df_agg)
        
        # Return preview and stats
        preview = df_agg.tail(10).to_dict(orient='records')
        for row in preview:
            row['date'] = row['date'].isoformat() if hasattr(row['date'], 'isoformat') else str(row['date'])
        
        stats = {
            'total_rows': len(df_agg),
            'date_range': {
                'start': df_agg['date'].min().isoformat(),
                'end': df_agg['date'].max().isoformat()
            },
            'sales_stats': {
                'mean': float(df_agg['sales'].mean()),
                'min': float(df_agg['sales'].min()),
                'max': float(df_agg['sales'].max()),
                'std': float(df_agg['sales'].std())
            }
        }
        
        return JSONResponse({
            'success': True,
            'preview': preview,
            'stats': stats,
            'filename': filename
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/upload")
async def upload_data(file: UploadFile = File(...)):
    """Upload CSV file and return data preview"""
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        df = df.rename(columns={df.columns[0]:'date', df.columns[1]:'sales'})
        df['date'] = pd.to_datetime(df['date'])
        df = preprocess_pipeline(df)
        
        # Return preview and stats
        preview = df.tail(10).to_dict(orient='records')
        for row in preview:
            row['date'] = row['date'].isoformat() if hasattr(row['date'], 'isoformat') else str(row['date'])
        
        stats = {
            'total_rows': len(df),
            'date_range': {
                'start': df['date'].min().isoformat(),
                'end': df['date'].max().isoformat()
            },
            'sales_stats': {
                'mean': float(df['sales'].mean()),
                'min': float(df['sales'].min()),
                'max': float(df['sales'].max()),
                'std': float(df['sales'].std())
            }
        }
        
        return JSONResponse({
            'success': True,
            'preview': preview,
            'stats': stats
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/visualize/sales")
async def visualize_sales(file: UploadFile = File(...)):
    """Generate sales visualization data"""
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        df = df.rename(columns={df.columns[0]:'date', df.columns[1]:'sales'})
        df['date'] = pd.to_datetime(df['date'])
        df = preprocess_pipeline(df)
        
        data = df[['date', 'sales']].copy()
        data['date'] = data['date'].dt.strftime('%Y-%m-%d')
        
        return JSONResponse({
            'success': True,
            'data': data.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.get("/visualize/sales/existing")
async def visualize_sales_existing(filename: str = 'sales_sample.csv'):
    """Generate sales visualization data from existing file"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), '../../data', filename)
        df = pd.read_csv(data_path, sep=';')
        
        if 'date' in df.columns and 'revenue' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df_agg = df.groupby('date')['revenue'].sum().reset_index()
            df_agg.columns = ['date', 'sales']
        else:
            df_agg = df.iloc[:, [0, 1]].copy()
            df_agg.columns = ['date', 'sales']
            df_agg['date'] = pd.to_datetime(df_agg['date'])
        
        df_agg = preprocess_pipeline(df_agg)
        data = df_agg[['date', 'sales']].copy()
        data['date'] = data['date'].dt.strftime('%Y-%m-%d')
        
        return JSONResponse({
            'success': True,
            'data': data.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/visualize/seasonality")
async def visualize_seasonality(file: UploadFile = File(...)):
    """Generate seasonality visualization data"""
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        df = df.rename(columns={df.columns[0]:'date', df.columns[1]:'sales'})
        df['date'] = pd.to_datetime(df['date'])
        df = preprocess_pipeline(df)
        
        df['month'] = df['date'].dt.month
        agg = df.groupby('month')['sales'].mean().reset_index()
        
        return JSONResponse({
            'success': True,
            'data': agg.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.get("/visualize/seasonality/existing")
async def visualize_seasonality_existing(filename: str = 'sales_sample.csv'):
    """Generate seasonality visualization data from existing file"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), '../../data', filename)
        df = pd.read_csv(data_path, sep=';')
        
        if 'date' in df.columns and 'revenue' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df_agg = df.groupby('date')['revenue'].sum().reset_index()
            df_agg.columns = ['date', 'sales']
        else:
            df_agg = df.iloc[:, [0, 1]].copy()
            df_agg.columns = ['date', 'sales']
            df_agg['date'] = pd.to_datetime(df_agg['date'])
        
        df_agg = preprocess_pipeline(df_agg)
        df_agg['month'] = df_agg['date'].dt.month
        agg = df_agg.groupby('month')['sales'].mean().reset_index()
        
        return JSONResponse({
            'success': True,
            'data': agg.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/predict/prophet")
async def predict_prophet(file: UploadFile = File(...), periods: int = Form(30)):
    """Predict using Prophet model"""
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        df = df.rename(columns={df.columns[0]:'date', df.columns[1]:'sales'})
        df['date'] = pd.to_datetime(df['date'])
        df = preprocess_pipeline(df)
        
        from src.train_prophet import train_prophet
        m = train_prophet(df)
        res = forecast_prophet(m, periods=periods)
        
        forecast_data = res.tail(periods)[['date', 'pred']].copy()
        forecast_data['date'] = forecast_data['date'].dt.strftime('%Y-%m-%d')
        
        return JSONResponse({
            'success': True,
            'predictions': forecast_data.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/predict/prophet/existing")
async def predict_prophet_existing(filename: str = Form('sales_sample.csv'), periods: int = Form(30)):
    """Predict using Prophet model with existing file"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), '../../data', filename)
        df = pd.read_csv(data_path, sep=';')
        
        if 'date' in df.columns and 'revenue' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df_agg = df.groupby('date')['revenue'].sum().reset_index()
            df_agg.columns = ['date', 'sales']
        else:
            df_agg = df.iloc[:, [0, 1]].copy()
            df_agg.columns = ['date', 'sales']
            df_agg['date'] = pd.to_datetime(df_agg['date'])
            
        df_agg = preprocess_pipeline(df_agg)
        
        from src.train_prophet import train_prophet
        m = train_prophet(df_agg)
        res = forecast_prophet(m, periods=periods)
        
        forecast_data = res.tail(periods)[['date', 'pred']].copy()
        forecast_data['date'] = forecast_data['date'].dt.strftime('%Y-%m-%d')
        
        return JSONResponse({
            'success': True,
            'predictions': forecast_data.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/predict/lstm")
async def predict_lstm(file: UploadFile = File(...), periods: int = Form(30), lookback: int = Form(30)):
    """Predict using LSTM model"""
    try:
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        df = df.rename(columns={df.columns[0]:'date', df.columns[1]:'sales'})
        df['date'] = pd.to_datetime(df['date'])
        df = preprocess_pipeline(df)
        
        res = forecast_lstm(df, lookback=lookback, steps=periods)
        res['date'] = pd.to_datetime(res['date']).dt.strftime('%Y-%m-%d')
        
        return JSONResponse({
            'success': True,
            'predictions': res.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

@app.post("/predict/lstm/existing")
async def predict_lstm_existing(filename: str = Form('sales_sample.csv'), periods: int = Form(30), lookback: int = Form(30)):
    """Predict using LSTM model with existing file"""
    try:
        data_path = os.path.join(os.path.dirname(__file__), '../../data', filename)
        df = pd.read_csv(data_path, sep=';')
        
        if 'date' in df.columns and 'revenue' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df_agg = df.groupby('date')['revenue'].sum().reset_index()
            df_agg.columns = ['date', 'sales']
        else:
            df_agg = df.iloc[:, [0, 1]].copy()
            df_agg.columns = ['date', 'sales']
            df_agg['date'] = pd.to_datetime(df_agg['date'])
            
        df_agg = preprocess_pipeline(df_agg)
        
        res = forecast_lstm(df_agg, lookback=lookback, steps=periods)
        res['date'] = pd.to_datetime(res['date']).dt.strftime('%Y-%m-%d')
        
        return JSONResponse({
            'success': True,
            'predictions': res.to_dict(orient='records')
        })
    except Exception as e:
        return JSONResponse({'success': False, 'error': str(e)}, status_code=400)

if __name__ == "__main__":
    uvicorn.run("src.api.main_fastapi:app", host="0.0.0.0", port=8000, reload=True)
