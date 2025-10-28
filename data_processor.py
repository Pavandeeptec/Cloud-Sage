import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_data(days=365):
    """
    Generate sample cloud cost data for testing
    """
    data = []
    base_date = datetime.now() - timedelta(days=days)
    
    services = ['EC2', 'S3', 'RDS', 'Lambda', 'CloudFront', 'DynamoDB']
    regions = ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
    
    for i in range(days):
        date = base_date + timedelta(days=i)
        # Simulate some seasonal patterns and growth
        trend_factor = 1 + (i / days) * 0.5  # 50% growth over the period
        seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * i / 30)  # Monthly seasonality
        
        for service in services:
            # Base cost varies by service
            base_cost = {
                'EC2': 500,
                'S3': 200,
                'RDS': 400,
                'Lambda': 150,
                'CloudFront': 100,
                'DynamoDB': 120
            }[service]
            
            # Add some randomness
            cost = base_cost * trend_factor * seasonal_factor * random.uniform(0.8, 1.2)
            usage = cost * random.uniform(0.5, 2.0)  # Usage correlates with cost
            region = random.choice(regions)
            
            data.append({
                'date': date,
                'service_name': service,
                'cost': round(cost, 2),
                'usage_amount': round(usage, 2),
                'region': region
            })
    
    # Introduce some anomalies
    anomaly_indices = random.sample(range(len(data)), 20)
    for idx in anomaly_indices:
        data[idx]['cost'] *= random.uniform(3, 10)  # 3-10x increase
        data[idx]['usage_amount'] *= random.uniform(2, 5)
    
    return pd.DataFrame(data)

def load_csv_data(file_path):
    """
    Load cloud cost data from CSV
    Expected columns: date, service_name, cost, usage_amount, region
    """
    df = pd.read_csv(file_path)
    df['date'] = pd.to_datetime(df['date'])
    return df

def prepare_time_series_data(df):
    """
    Prepare data for time series forecasting
    """
    # Group by date and sum costs
    daily_costs = df.groupby('date')['cost'].sum().reset_index()
    daily_costs.columns = ['ds', 'y']  # Prophet expects these column names
    return daily_costs