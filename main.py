from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import pandas as pd
from datetime import datetime
import json

from models import init_db, get_db, CostRecord, PredictionRecord, AnomalyRecord
from data_processor import generate_sample_data, prepare_time_series_data
from ai_models import CostForecaster, AnomalyDetector, Optimizer

app = FastAPI(title="CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# Global variables for models
forecaster = CostForecaster()
anomaly_detector = AnomalyDetector()
optimizer = Optimizer()
historical_data = None

class CostPredictionResponse(BaseModel):
    date: str
    predicted_cost: float
    confidence_lower: float
    confidence_upper: float
    explanation: Dict

class AnomalyResponse(BaseModel):
    date: str
    service_name: str
    cost: float
    expected_cost: float
    anomaly_score: float
    description: str

class RecommendationResponse(BaseModel):
    service: str
    savings_potential: float
    recommendation: str

@app.on_event("startup")
async def startup_event():
    """
    Load sample data on startup
    """
    global historical_data
    # Generate sample data
    historical_data = generate_sample_data()
    
    # Save to database
    db = next(get_db())
    for _, row in historical_data.iterrows():
        cost_record = CostRecord(
            date=row['date'],
            service_name=row['service_name'],
            cost=row['cost'],
            usage_amount=row['usage_amount'],
            region=row['region']
        )
        db.add(cost_record)
    db.commit()

@app.get("/")
async def root():
    return {"message": "CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor"}

@app.get("/predict-cost", response_model=List[CostPredictionResponse])
async def predict_cost():
    """
    Predict cloud costs for the next month using time-series forecasting
    """
    global historical_data, forecaster
    
    if historical_data is None:
        raise HTTPException(status_code=500, detail="No historical data available")
    
    # Prepare data for forecasting
    ts_data = prepare_time_series_data(historical_data)
    
    # Train model and forecast
    forecaster.train_forecast_model(ts_data)
    forecast = forecaster.forecast_next_month()
    
    # Get explanations
    explanations = forecaster.explain_forecast(ts_data, forecast)
    
    # Format response
    predictions = []
    for _, row in forecast.iterrows():
        # Find corresponding explanation
        exp_row = explanations[explanations['ds'] == row['ds']]
        explanation = {}
        if not exp_row.empty:
            explanation = {
                "trend": float(exp_row['trend'].iloc[0]),
                "yearly_seasonality": float(exp_row['yearly'].iloc[0]),
                "weekly_seasonality": float(exp_row['weekly'].iloc[0])
            }
        
        predictions.append(CostPredictionResponse(
            date=row['ds'].strftime('%Y-%m-%d'),
            predicted_cost=float(row['yhat']),
            confidence_lower=float(row['yhat_lower']),
            confidence_upper=float(row['yhat_upper']),
            explanation=explanation
        ))
    
    # Save predictions to database
    db = next(get_db())
    for pred in predictions[:5]:  # Save first 5 predictions
        pred_record = PredictionRecord(
            date=datetime.strptime(pred.date, '%Y-%m-%d'),
            predicted_cost=pred.predicted_cost,
            confidence_interval_lower=pred.confidence_lower,
            confidence_interval_upper=pred.confidence_upper
        )
        db.add(pred_record)
    db.commit()
    
    return predictions

@app.get("/detect-anomaly", response_model=List[AnomalyResponse])
async def detect_anomaly():
    """
    Detect anomalies in cloud cost and usage
    """
    global historical_data, anomaly_detector
    
    if historical_data is None:
        raise HTTPException(status_code=500, detail="No historical data available")
    
    # Detect anomalies
    anomalies = anomaly_detector.detect_anomalies(historical_data)
    
    # Format response
    anomaly_responses = []
    for _, row in anomalies.iterrows():
        anomaly_responses.append(AnomalyResponse(
            date=row['date'].strftime('%Y-%m-%d'),
            service_name=row['service_name'],
            cost=row['cost'],
            expected_cost=row['cost'] * 0.7,  # Simulated expected cost
            anomaly_score=float(row['anomaly_score']),
            description=f"Unexpected cost spike in {row['service_name']} service"
        ))
    
    # Save anomalies to database
    db = next(get_db())
    for anomaly in anomaly_responses[:10]:  # Save first 10 anomalies
        anomaly_record = AnomalyRecord(
            date=datetime.strptime(anomaly.date, '%Y-%m-%d'),
            service_name=anomaly.service_name,
            cost=anomaly.cost,
            expected_cost=anomaly.expected_cost,
            anomaly_score=anomaly.anomaly_score,
            description=anomaly.description
        )
        db.add(anomaly_record)
    db.commit()
    
    return anomaly_responses

@app.get("/recommend-optimization", response_model=List[RecommendationResponse])
async def recommend_optimization():
    """
    Recommend cost optimization strategies
    """
    global historical_data, optimizer
    
    if historical_data is None:
        raise HTTPException(status_code=500, detail="No historical data available")
    
    # Get recommendations
    recommendations = optimizer.recommend_optimizations(historical_data)
    
    # Convert to response format
    recommendation_responses = []
    for rec in recommendations:
        recommendation_responses.append(RecommendationResponse(
            service=rec['service'],
            savings_potential=rec['savings_potential'],
            recommendation=rec['recommendation']
        ))
    
    return recommendation_responses

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)