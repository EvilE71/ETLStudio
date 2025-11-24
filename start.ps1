#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start MyPersonalDeveloper Platform
.DESCRIPTION
    Starts the Flask server for ETL Studio / MyPersonalDeveloper platform
    Run this script in a separate PowerShell terminal (outside VS Code for stability)
#>

# Set error handling
$ErrorActionPreference = "Stop"

# Banner
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "🚀 MyPersonalDeveloper Platform - Startup Script" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path "app.py")) {
    Write-Host "❌ Error: app.py not found!" -ForegroundColor Red
    Write-Host "   Please run this script from C:\ETLStudio directory" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Python installation
Write-Host "🔍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Python not found! Please install Python 3.13+" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if virtual environment exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "🐍 Activating virtual environment..." -ForegroundColor Yellow
    & "venv\Scripts\Activate.ps1"
    Write-Host "   ✅ Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "⚠️  No virtual environment found (optional)" -ForegroundColor Yellow
}

# Check database
Write-Host "🗄️  Checking database..." -ForegroundColor Yellow
if (Test-Path "data\etl_studio.db") {
    Write-Host "   ✅ Database found" -ForegroundColor Green
} else {
    Write-Host "   ⚠️  Database will be created on first run" -ForegroundColor Yellow
}

# Kill any existing Flask processes on port 5001
Write-Host "🔍 Checking for existing server on port 5001..." -ForegroundColor Yellow
$existingProcess = Get-NetTCPConnection -LocalPort 5001 -State Listen -ErrorAction SilentlyContinue
if ($existingProcess) {
    $processId = $existingProcess.OwningProcess
    Write-Host "   ⚠️  Found existing process (PID: $processId), stopping it..." -ForegroundColor Yellow
    Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    Write-Host "   ✅ Port 5001 cleared" -ForegroundColor Green
} else {
    Write-Host "   ✅ Port 5001 is available" -ForegroundColor Green
}

# Show startup info
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "📋 Platform Information" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   🌐 URL:        http://localhost:5001" -ForegroundColor White
Write-Host "   🔐 Login:      http://localhost:5001/login" -ForegroundColor White
Write-Host "   🎨 Theme:      http://localhost:5001/settings/theme" -ForegroundColor White
Write-Host ""
Write-Host "📧 Credentials:" -ForegroundColor Cyan
Write-Host "   S4M Admin:     admin@s4m.nl / S4M2025!" -ForegroundColor White
Write-Host "   Default User:  erwin.schmidt@invest-it.nl / ChangeMeNow123!" -ForegroundColor White
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "🚀 Starting Flask Server..." -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start Flask
try {
    python app.py
} catch {
    Write-Host ""
    Write-Host "❌ Server stopped unexpectedly" -ForegroundColor Red
    Write-Host "   Error: $_" -ForegroundColor Red
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}
