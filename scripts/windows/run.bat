@echo off
echo ============================================
echo    Animal Tracking System - Running...
echo ============================================
echo.

REM Navigate to project root
cd /d %~dp0..\..

REM Check if virtual environment exists
if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo.
    echo Please run setup.bat first to install dependencies.
    echo.
    pause
    exit /b 1
)

REM Check for source code in multiple locations
if exist "src\yolomultiple_singleview.py" (
    set SOURCE_FILE=src\yolomultiple_singleview.py
) else if exist "yolomultiple_singleview.py" (
    set SOURCE_FILE=yolomultiple_singleview.py
) else (
    echo ERROR: Source code not found!
    echo.
    echo Looking for: yolomultiple_singleview.py
    echo Checked locations:
    echo - src\yolomultiple_singleview.py
    echo - yolomultiple_singleview.py (root folder)
    echo.
    echo Make sure all files are properly extracted.
    pause
    exit /b 1
)

echo Found source code: %SOURCE_FILE%
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting animal tracker...
python %SOURCE_FILE%

echo.
if errorlevel 1 (
    echo ERROR: Application crashed with error code %errorlevel%
    echo.
    echo Please check:
    echo 1. Webcam is connected and accessible
    echo 2. No other applications are using the webcam
    echo 3. Your system meets the requirements
) else (
    echo Application closed successfully.
)

echo.
pause