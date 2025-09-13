@echo off
title Emjack Mart - Stop Server
cls

echo.
echo ===============================================
echo          EMJACK BUSINESS MANAGER
echo ===============================================
echo.
echo Stopping Business Manager server...
echo.

REM Kill any running uvicorn processes
taskkill /f /im python.exe /fi "windowtitle eq Business Manager*" >nul 2>&1
taskkill /f /im python.exe /fi "commandline eq *uvicorn*" >nul 2>&1

echo ✅ Business Manager server stopped
echo.
echo You can now safely close this window or
echo run start_business_manager.bat to restart.
echo.
pause