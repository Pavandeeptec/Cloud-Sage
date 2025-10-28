# CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor

CloudSage is an MVP solution for monitoring and predicting cloud spending while detecting anomalies in cost and usage. It uses AI to provide cost forecasts, identify overuse, and suggest optimizations.

## Features

- **Cost Forecasting**: Predict next month's cloud costs using time-series forecasting
- **Anomaly Detection**: Identify sudden cost or usage spikes
- **Optimization Recommendations**: Get actionable insights to reduce cloud spending
- **Explainable AI**: Understand what factors are driving cost changes with SHAP explanations
- **Dashboard**: Visualize data and insights in an easy-to-use interface

## Tech Stack

- **Backend**: Python, FastAPI
- **Frontend**: Streamlit
- **AI/ML**: Prophet (forecasting), Isolation Forest (anomaly detection), SHAP (explainability)
- **Database**: SQLite
- **Data Processing**: Pandas, NumPy

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd cloud-cost-auditor
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the backend API server:
   ```bash
   python main.py
   ```
   The API will be available at `http://localhost:8000`

2. In a new terminal, start the Streamlit dashboard:
   ```bash
   streamlit run dashboard.py
   ```
   The dashboard will open in your browser at `http://localhost:8501`

## API Endpoints

- `GET /predict-cost`: Get cost predictions for the next month
- `GET /detect-anomaly`: Detect anomalies in cloud usage/cost
- `GET /recommend-optimization`: Get cost optimization recommendations
- `GET /`: API root with welcome message
- `GET /health`: Health check endpoint

## Project Structure

```
.
├── main.py              # FastAPI backend application
├── dashboard.py         # Streamlit frontend dashboard
├── models.py            # Database models
├── data_processor.py    # Data processing utilities
├── ai_models.py         # AI/ML models for forecasting and anomaly detection
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## How It Works

1. **Data Input**: The system generates sample cloud cost data on startup (in a production environment, this would connect to AWS Cost Explorer API or load from CSV)

2. **Cost Forecasting**: Uses Facebook Prophet to predict future costs based on historical patterns, seasonality, and trends

3. **Anomaly Detection**: Uses Isolation Forest to identify unusual cost or usage patterns

4. **Optimization Recommendations**: Analyzes spending patterns and provides actionable recommendations

5. **Explainability**: Uses SHAP to explain the factors contributing to cost predictions and anomalies

## Future Enhancements

- Integration with real AWS Cost Explorer API
- CO₂ emission estimation per resource usage
- Email/SMS alerts for cost spikes
- More sophisticated optimization algorithms
- Multi-cloud support (Azure, GCP)
- Enhanced dashboard with more visualizations

## License

This project is licensed under the MIT License.