@echo off
REM EXPENDABLE_SPYDER_BOT Installation Script v3.0.0
REM Author: Ian Carter Kulani

setlocal enabledelayedexpansion

echo 🕷️ EXPENDABLE_SPYDER_BOT v3.0.0 - Installation Script
echo ========================================================

REM Check Python version
python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.7+ from python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%I in ('python --version 2^>^&1') do set PYTHON_VER=%%I
echo ✅ Python %PYTHON_VER% detected

REM Check Windows version
ver | find "10.0" > nul
if errorlevel 1 (
    echo ⚠️ Windows 10 or later recommended
)

REM Create virtual environment
echo 📦 Creating Python virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo 📦 Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install requirements
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Install optional dependencies
echo 📦 Installing optional dependencies...
pip install flask-socketio flask-cors 2>nul
pip install matplotlib seaborn numpy reportlab 2>nul
pip install beautifulsoup4 lxml 2>nul
pip install pyshorteners python-whois qrcode 2>nul

REM Create config directory
if not exist "%USERPROFILE%\.expendable_spyder_bot" (
    mkdir "%USERPROFILE%\.expendable_spyder_bot"
)

echo.
echo ✅ Installation complete!
echo.
echo 📋 To start the bot:
echo   venv\Scripts\activate
echo   python expendable_spyder_bot.py
echo.
echo ⚠️  For authorized security testing only
echo.

pause