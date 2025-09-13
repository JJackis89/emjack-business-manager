@echo off
title Business Manager - Setup & Check Dependencies
cls

echo.
echo ===============================================
echo          EMJACK BUSINESS MANAGER
echo               SETUP & CHECK
echo ===============================================
echo.

REM Navigate to the application directory
cd /d "C:\Users\justi\Documents\Emjack Biz"

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.13 or later.
    echo    Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python found: 
python --version

echo.
echo Checking required packages...
echo.

REM Check if requirements.txt exists
if not exist "requirements.txt" (
    echo ⚠️  requirements.txt not found, checking individual packages...
) else (
    echo 📦 Installing/updating packages from requirements.txt...
    pip install -r requirements.txt
)

echo.
echo Checking individual packages...

REM Check FastAPI
python -c "import fastapi; print('✅ FastAPI:', fastapi.__version__)" 2>nul || (
    echo ❌ FastAPI not found, installing...
    pip install fastapi
)

REM Check Uvicorn
python -c "import uvicorn; print('✅ Uvicorn:', uvicorn.__version__)" 2>nul || (
    echo ❌ Uvicorn not found, installing...
    pip install uvicorn
)

REM Check SQLAlchemy
python -c "import sqlalchemy; print('✅ SQLAlchemy:', sqlalchemy.__version__)" 2>nul || (
    echo ❌ SQLAlchemy not found, installing...
    pip install sqlalchemy==1.4.53
)

REM Check Jinja2
python -c "import jinja2; print('✅ Jinja2:', jinja2.__version__)" 2>nul || (
    echo ❌ Jinja2 not found, installing...
    pip install jinja2
)

REM Check other packages
python -c "import pydantic; print('✅ Pydantic:', pydantic.__version__)" 2>nul || pip install pydantic
python -c "import psycopg2; print('✅ Psycopg2: OK')" 2>nul || pip install psycopg2-binary

echo.
echo ===============================================
echo.
echo 🔧 Setup complete! Checking database...
echo.

REM Initialize database if needed
if exist "init_db.py" (
    echo 🗄️  Initializing database...
    python init_db.py
)

echo.
echo ✅ Business Manager is ready to use!
echo.
echo Next steps:
echo   1. Double-click 'start_business_manager.bat' to start the server
echo   2. Open your browser to http://localhost:8001
echo   3. Start adding your business data
echo.
echo ===============================================
pause