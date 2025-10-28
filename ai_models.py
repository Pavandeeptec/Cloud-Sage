import pandas as pd
import numpy as np
from prophet import Prophet
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import shap
import warnings
warnings.filterwarnings("ignore")

class CostForecaster:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        
    def train_forecast_model(self, df):
        """
        Train Prophet model for cost forecasting
        """
        # Prophet expects 'ds' and 'y' columns
        df_prophet = df[['ds', 'y']].copy()
        
        # Initialize and fit Prophet model
        self.model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            changepoint_prior_scale=0.05
        )
        
        self.model.fit(df_prophet)
        return self.model
    
    def forecast_next_month(self):
        """
        Forecast costs for the next 30 days
        """
        if self.model is None:
            raise ValueError("Model not trained yet. Call train_forecast_model first.")
            
        # Create future dataframe
        future = self.model.make_future_dataframe(periods=30)
        forecast = self.model.predict(future)
        
        # Get only future predictions (next 30 days)
        next_month_forecast = forecast.tail(30)
        
        return next_month_forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
    
    def explain_forecast(self, df, forecast):
        """
        Use SHAP to explain the forecast
        """
        # For Prophet, we can use the component breakdown
        forecast_components = self.model.predict(df)
        
        # Return component contributions
        components = forecast_components[['ds', 'trend', 'yearly', 'weekly']]
        return components

class AnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42)
        
    def detect_anomalies(self, df):
        """
        Detect anomalies in cost data
        """
        # Prepare features for anomaly detection
        features = df[['cost', 'usage_amount']].copy()
        
        # Scale features
        scaled_features = self.scaler.fit_transform(features)
        
        # Fit and predict anomalies
        self.model.fit(scaled_features)
        anomaly_scores = self.model.decision_function(scaled_features)
        predictions = self.model.predict(scaled_features)
        
        # Add results to dataframe
        df_result = df.copy()
        df_result['anomaly_score'] = anomaly_scores
        df_result['is_anomaly'] = predictions  # -1 for anomaly, 1 for normal
        
        # Filter anomalies
        anomalies = df_result[df_result['is_anomaly'] == -1]
        
        return anomalies
    
    def explain_anomaly(self, df, anomaly_index):
        """
        Use SHAP to explain why a point is anomalous
        """
        # For Isolation Forest, we can use SHAP to explain
        explainer = shap.TreeExplainer(self.model)
        
        # Prepare data for explanation
        features = df[['cost', 'usage_amount']].copy()
        scaled_features = self.scaler.transform(features)
        
        # Get SHAP values for the anomaly
        shap_values = explainer.shap_values(scaled_features[anomaly_index:anomaly_index+1])
        
        return shap_values

class Optimizer:
    def __init__(self):
        pass
    
    def recommend_optimizations(self, df):
        """
        Recommend cost optimization strategies
        """
        recommendations = []
        
        # Group by service to identify high-cost services
        service_costs = df.groupby('service_name')['cost'].sum().sort_values(ascending=False)
        
        # Recommend optimization for top 3 services
        for service, total_cost in service_costs.head(3).items():
            if total_cost > 10000:  # Threshold for recommendation
                recommendations.append({
                    'service': service,
                    'savings_potential': round(total_cost * 0.2, 2),  # Assume 20% savings possible
                    'recommendation': f'Consider reserved instances for {service} to reduce costs by up to 20%'
                })
            elif total_cost > 5000:
                recommendations.append({
                    'service': service,
                    'savings_potential': round(total_cost * 0.15, 2),  # Assume 15% savings possible
                    'recommendation': f'Optimize {service} usage by rightsizing instances'
                })
        
        # Check for unused resources (high usage but low cost might indicate inefficiency)
        usage_efficiency = df.groupby('service_name').apply(
            lambda x: x['cost'].sum() / x['usage_amount'].sum() if x['usage_amount'].sum() > 0 else 0
        ).sort_values()
        
        for service, efficiency in usage_efficiency.head(2).items():
            if efficiency < 0.1:  # Low efficiency threshold
                recommendations.append({
                    'service': service,
                    'savings_potential': 0,
                    'recommendation': f'Investigate {service} for potential underutilization'
                })
        
        return recommendations