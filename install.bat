@echo off
REM PDF Preflight Checker - Dependency Installer
REM This file installs the required Python libraries

echo.
echo ========================================
echo   PDF PREFLIGHT CHECKER
echo   INSTALLATION
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo Python detected. Installing required libraries...
echo.
echo This may take a few minutes...
echo.

REM Install required packages
python -m pip install --upgrade pip
python -m pip install -r "%~dp0requirements.txt"

if errorlevel 1 (
    echo.
    echo ERROR: Installation failed.
    echo Please check your internet connection and try again.
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   INSTALLATION COMPLETE!
echo ========================================
echo.
echo The PDF Preflight Checker is now ready to use.
echo.
echo To start the tool, double-click: RUN_PDF_CHECKER.bat
echo.
pause