@echo off
REM Quick Start - MyPersonalDeveloper Platform
REM Opens server in separate PowerShell window

title MyPersonalDeveloper - Launcher

echo.
echo ============================================================
echo  MyPersonalDeveloper Platform - Quick Start
echo ============================================================
echo.
echo  Starting server in new window...
echo.

cd /d "%~dp0"

REM Start Flask server in new window
start "MyPersonalDeveloper Server" powershell.exe -NoExit -ExecutionPolicy Bypass -Command ^
"Write-Host '============================================================' -ForegroundColor Cyan; ^
Write-Host ' MyPersonalDeveloper Platform Server' -ForegroundColor Cyan; ^
Write-Host '============================================================' -ForegroundColor Cyan; ^
Write-Host ''; ^
Write-Host '  URL:     http://localhost:5001' -ForegroundColor Green; ^
Write-Host '  Login:   admin@s4m.nl / S4M2025!' -ForegroundColor Yellow; ^
Write-Host ''; ^
Write-Host '  Press CTRL+C to stop the server' -ForegroundColor Red; ^
Write-Host '============================================================' -ForegroundColor Cyan; ^
Write-Host ''; ^
cd '%~dp0'; ^
python app.py"

echo.
echo  Server window opened!
echo.
echo  URL:     http://localhost:5001
echo  Login:   admin@s4m.nl / S4M2025!
echo.
echo  Close the server window to stop the server.
echo.

timeout /t 3
exit
