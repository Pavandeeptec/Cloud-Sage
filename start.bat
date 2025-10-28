@echo off
echo Starting CloudSage - AI-Powered Green Cloud Cost & Compliance Auditor
echo.

echo Installing dependencies...
pip install -r requirements.txt
echo.

echo Starting backend API server...
start "CloudSage API" /D "%cd%" python main.py

echo.
echo Waiting for API to start...
timeout /t 5 /nobreak >nul

echo.
echo Starting dashboard...
streamlit run dashboard.py

echo.
echo CloudSage is now running!
pause