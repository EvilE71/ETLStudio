@echo off
REM Start MyPersonalDeveloper Platform in NEW WINDOW
REM Double-click this file to start the server

cd /d "%~dp0"

REM Start in a new PowerShell window that stays open
start "MyPersonalDeveloper Server" powershell.exe -NoExit -ExecutionPolicy Bypass -Command "cd '%~dp0'; python app.py"

echo.
echo ============================================================
echo Server is starting in a new window...
echo ============================================================
echo.
echo  URL:     http://localhost:5001
echo  Login:   admin@s4m.nl / S4M2025!
echo.
echo Close the PowerShell window to stop the server.
echo ============================================================
echo.

timeout /t 3
exit
