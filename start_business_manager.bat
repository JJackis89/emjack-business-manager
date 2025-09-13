@echo off
title Emjack Mart - Starting Server...
cls

echo.
echo ===============================================
echo          EMJACK BUSINESS MANAGER
echo ===============================================
echo.
echo Starting your Business Manager application...
echo.

REM Navigate to the application directory
cd /d "C:\Users\justi\Documents\Emjack Biz"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.13 or later.
    echo    Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if the main.py file exists
if not exist "main.py" (
    echo ❌ main.py not found! Please ensure you're in the correct directory.
    pause
    exit /b 1
)

echo ✅ Python found
echo ✅ Application files found
echo.
echo Starting FastAPI server...
echo.
echo 🌐 Your Business Manager will be available at:
echo    http://localhost:8001
echo.
echo 📊 Dashboard: http://localhost:8001/dashboard
echo 👥 Clients:   http://localhost:8001/clients
echo 🛒 Sales:     http://localhost:8001/sales
echo 💰 Payments:  http://localhost:8001/payments
echo 📦 Inventory: http://localhost:8001/inventory
echo 📈 Reports:   http://localhost:8001/reports
echo 🧾 Invoices:  http://localhost:8001/invoices
echo.
echo ⚠️  Keep this window open while using the application
echo    Press Ctrl+C to stop the server
echo.
echo ===============================================
echo.

REM Start the FastAPI server
C:/Python313/python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload

REM If the server stops, show this message
echo.
echo ===============================================
echo Server stopped. 
echo Press any key to exit...
pause >nul