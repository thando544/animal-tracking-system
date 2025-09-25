@echo off
echo ============================================
echo    Animal Tracking System - Setup Wizard
echo ============================================
echo.

REM Check if requirements.txt exists
if not exist "requirements.txt" (
    echo Warning: requirements.txt not found!
    echo Creating default requirements file...
    (
        echo opencv-python^>=4.8.0
        echo ultralytics^>=8.0.200
        echo numpy^>=1.24.0
    ) > requirements.txt
    echo Created requirements.txt with default packages.
)

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies!
    echo Trying to install manually...
    pip install opencv-python ultralytics numpy
)

echo.
echo Checking if main Python file exists...
if not exist "src\yolomultiple_singleview.py" (
    if not exist "yolomultiple_singleview.py" (
        echo WARNING: Main Python file yolomultiple_singleview.py not found!
        echo Please make sure to add your Python file to the project.
    )
)

echo.
echo ============================================
echo    SETUP COMPLETED!
echo ============================================
echo.
echo To run the system:
echo 1. Make sure yolomultiple_singleview.py is in src/ folder or root
echo 2. Double-click RUN.bat
echo.
pause