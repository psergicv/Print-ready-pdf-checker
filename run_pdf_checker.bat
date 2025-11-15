@echo off
REM PDF Preflight Checker Launcher
REM This file launches the PDF preflight checker tool

echo.
echo ========================================
echo   PDF PREFLIGHT CHECKER
echo ========================================
echo.
echo Starting PDF analysis tool...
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

REM Run the PDF preflight checker
python "%~dp0pdf_preflight.py"

REM Check if the script ran successfully
if errorlevel 1 (
    echo.
    echo An error occurred while running the tool.
    echo Please check the error message above.
    echo.
    pause
)

exit /b 0