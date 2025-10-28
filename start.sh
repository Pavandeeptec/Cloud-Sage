#!/bin/bash

echo "Starting CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor"
echo ""

echo "Installing dependencies..."
pip install -r requirements.txt
echo ""

echo "Starting backend API server..."
python main.py &
API_PID=$!
echo "API server started with PID $API_PID"

echo ""
echo "Waiting for API to start..."
sleep 5

echo ""
echo "Starting dashboard..."
streamlit run dashboard.py

echo ""
echo "To stop the API server, run: kill $API_PID"