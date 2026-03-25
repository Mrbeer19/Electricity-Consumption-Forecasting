@echo off
title Smart AI Electricity Predictor
echo Installing required dependencies...
pip install -r requirements.txt

echo.
echo Starting the Flask Web Server...
echo The browser will open shortly at http://localhost:5000

:: Start the browser and wait a moment for the server to spin up
start http://localhost:5000
python app.py

pause
