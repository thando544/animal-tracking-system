@echo off
echo ============================================
echo    Animal Tracking System
echo ============================================
echo.

REM 
if not exist "venv\" (
    echo ERROR: Run setup.bat first!
    pause
    exit /b 1
)

REM 
call venv\Scripts\activate.bat
python yolomultiple_singleview.py

pause