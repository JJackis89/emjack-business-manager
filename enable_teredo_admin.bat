@echo off
REM Enable IPv6 Teredo tunnel as Administrator
echo Enabling IPv6 Teredo tunnel (requires Administrator privileges)...

netsh interface teredo set state enabled
echo.
echo Checking Teredo state...
netsh interface teredo show state
echo.
echo Waiting for tunnel to establish...
timeout /t 10 /nobreak >nul
echo.
echo Final Teredo state:
netsh interface teredo show state
echo.
echo You can now try connecting to Supabase again.
pause