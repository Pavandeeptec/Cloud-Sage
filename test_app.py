import unittest
import sys
import os
from fastapi.testclient import TestClient
import pandas as pd
from datetime import datetime

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app
from data_processor import generate_sample_data, prepare_time_series_data
from ai_models import CostForecaster, AnomalyDetector, Optimizer

class TestCloudSage(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        
    def test_root_endpoint(self):
        """Test that the root endpoint returns the correct message"""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["message"], "CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor")
    
    def test_health_endpoint(self):
        """Test that the health endpoint returns healthy status"""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")
    
    def test_data_generation(self):
        """Test that sample data generation works"""
        df = generate_sample_data(days=30)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        self.assertIn('date', df.columns)
        self.assertIn('cost', df.columns)
        self.assertIn('service_name', df.columns)
    
    def test_time_series_preparation(self):
        """Test that time series data preparation works"""
        df = generate_sample_data(days=30)
        ts_data = prepare_time_series_data(df)
        self.assertIsInstance(ts_data, pd.DataFrame)
        self.assertIn('ds', ts_data.columns)
        self.assertIn('y', ts_data.columns)
    
    def test_forecaster_training(self):
        """Test that the forecaster can be trained"""
        df = generate_sample_data(days=90)
        ts_data = prepare_time_series_data(df)
        
        forecaster = CostForecaster()
        model = forecaster.train_forecast_model(ts_data)
        self.assertIsNotNone(model)
    
    def test_anomaly_detection(self):
        """Test that anomaly detection works"""
        df = generate_sample_data(days=30)
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(df)
        self.assertIsInstance(anomalies, pd.DataFrame)

if __name__ == "__main__":
    unittest.main()