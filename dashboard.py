import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# Set page config
st.set_page_config(
    page_title="CloudSage - Cloud Cost Auditor",
    page_icon="📊",
    layout="wide"
)

# Title and description
st.title("☁️ CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor")
st.markdown("""
This dashboard provides AI-powered insights into your cloud spending patterns, 
detects anomalies, and recommends cost optimization strategies.
""")

# Sidebar
st.sidebar.header("Controls")
api_base_url = st.sidebar.text_input("API Base URL", "http://localhost:8000")
refresh_data = st.sidebar.button("Refresh Data")

# Initialize session state
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
    st.session_state.predictions = []
    st.session_state.anomalies = []
    st.session_state.recommendations = []

# Function to fetch data from API
def fetch_data(endpoint):
    try:
        response = requests.get(f"{api_base_url}/{endpoint}")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error fetching {endpoint}: {response.status_code}")
            return []
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return []

# Load data if refresh button is clicked or data not loaded
if refresh_data or not st.session_state.data_loaded:
    with st.spinner("Loading data from API..."):
        st.session_state.predictions = fetch_data("predict-cost")
        st.session_state.anomalies = fetch_data("detect-anomaly")
        st.session_state.recommendations = fetch_data("recommend-optimization")
        st.session_state.data_loaded = True

# Main dashboard
tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Cost Forecast", "Anomalies", "Optimizations"])

# Tab 1: Overview
with tab1:
    st.header("Dashboard Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    if st.session_state.predictions:
        next_month_cost = st.session_state.predictions[0]["predicted_cost"]
        col1.metric("Next Month Forecast", f"${next_month_cost:,.0f}")
    else:
        col1.metric("Next Month Forecast", "N/A")
    
    if st.session_state.anomalies:
        anomaly_count = len(st.session_state.anomalies)
        col2.metric("Anomalies Detected", anomaly_count, f"{anomaly_count} issues")
    else:
        col2.metric("Anomalies Detected", "N/A")
    
    if st.session_state.recommendations:
        total_savings = sum([rec["savings_potential"] for rec in st.session_state.recommendations])
        col3.metric("Potential Savings", f"${total_savings:,.0f}")
        col4.metric("Recommendations", len(st.session_state.recommendations))
    else:
        col3.metric("Potential Savings", "N/A")
        col4.metric("Recommendations", "N/A")
    
    # Sample historical data visualization
    st.subheader("Sample Historical Cost Data")
    dates = pd.date_range(datetime.now() - timedelta(days=30), periods=30)
    costs = np.random.normal(5000, 1000, 30).cumsum() + 10000
    historical_df = pd.DataFrame({
        'Date': dates,
        'Cost': costs
    })
    
    fig_hist = px.line(historical_df, x='Date', y='Cost', title='Historical Cloud Costs (Sample)')
    st.plotly_chart(fig_hist, use_container_width=True)

# Tab 2: Cost Forecast
with tab2:
    st.header("Cost Forecasting")
    
    if st.session_state.predictions:
        # Convert predictions to DataFrame
        pred_df = pd.DataFrame(st.session_state.predictions)
        pred_df['date'] = pd.to_datetime(pred_df['date'])
        
        # Forecast chart
        fig_forecast = go.Figure()
        
        # Actual historical data (simulated)
        hist_dates = pd.date_range(datetime.now() - timedelta(days=30), periods=30)
        hist_costs = np.random.normal(5000, 500, 30).cumsum() + 10000
        fig_forecast.add_trace(go.Scatter(
            x=hist_dates,
            y=hist_costs,
            mode='lines',
            name='Historical',
            line=dict(color='blue')
        ))
        
        # Forecast data
        fig_forecast.add_trace(go.Scatter(
            x=pred_df['date'],
            y=pred_df['predicted_cost'],
            mode='lines',
            name='Forecast',
            line=dict(color='green')
        ))
        
        # Confidence interval
        fig_forecast.add_trace(go.Scatter(
            x=pd.concat([pred_df['date'], pred_df['date'][::-1]]),
            y=pd.concat([pred_df['confidence_upper'], pred_df['confidence_lower'][::-1]]),
            fill='toself',
            fillcolor='rgba(0,100,80,0.2)',
            line=dict(color='rgba(255,255,255,0)'),
            hoverinfo="skip",
            showlegend=True,
            name='Confidence Interval'
        ))
        
        fig_forecast.update_layout(
            title='Cloud Cost Forecast (Next 30 Days)',
            xaxis_title='Date',
            yaxis_title='Cost ($)',
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_forecast, use_container_width=True)
        
        # Forecast explanations
        st.subheader("Forecast Drivers")
        if 'explanation' in pred_df.columns and len(pred_df['explanation']) > 0:
            exp = pred_df['explanation'].iloc[0]
            if isinstance(exp, dict):
                st.write("The forecast is based on:")
                st.write(f"- Trend: {exp.get('trend', 0):+.2f}")
                st.write(f"- Yearly Seasonality: {exp.get('yearly_seasonality', 0):+.2f}")
                st.write(f"- Weekly Seasonality: {exp.get('weekly_seasonality', 0):+.2f}")
    else:
        st.info("No forecast data available. Click 'Refresh Data' to load.")

# Tab 3: Anomalies
with tab3:
    st.header("Anomaly Detection")
    
    if st.session_state.anomalies:
        # Convert anomalies to DataFrame
        anomaly_df = pd.DataFrame(st.session_state.anomalies)
        anomaly_df['date'] = pd.to_datetime(anomaly_df['date'])
        
        # Anomaly chart
        fig_anomaly = px.scatter(
            anomaly_df,
            x='date',
            y='cost',
            color='service_name',
            size='anomaly_score',
            hover_data=['description'],
            title='Detected Cost Anomalies'
        )
        
        st.plotly_chart(fig_anomaly, use_container_width=True)
        
        # Anomaly table
        st.subheader("Anomaly Details")
        st.dataframe(anomaly_df[['date', 'service_name', 'cost', 'expected_cost', 'anomaly_score', 'description']])
    else:
        st.info("No anomalies detected. Click 'Refresh Data' to check.")

# Tab 4: Optimizations
with tab4:
    st.header("Cost Optimization Recommendations")
    
    if st.session_state.recommendations:
        # Convert recommendations to DataFrame
        rec_df = pd.DataFrame(st.session_state.recommendations)
        
        # Recommendations chart
        if not rec_df.empty:
            fig_rec = px.bar(
                rec_df,
                x='service',
                y='savings_potential',
                title='Potential Savings by Service'
            )
            st.plotly_chart(fig_rec, use_container_width=True)
        
        # Recommendations table
        st.subheader("Detailed Recommendations")
        for _, rec in rec_df.iterrows():
            st.markdown(f"""
            <div style="border:1px solid #e0e0e0; border-radius:5px; padding:10px; margin:10px 0;">
                <h4>{rec['service']}</h4>
                <p><strong>Potential Savings:</strong> ${rec['savings_potential']:,.2f}</p>
                <p><strong>Recommendation:</strong> {rec['recommendation']}</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No recommendations available. Click 'Refresh Data' to load.")

# Footer
st.markdown("---")
st.markdown("CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor")