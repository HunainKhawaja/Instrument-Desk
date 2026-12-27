@echo off
setlocal
cd /d "%~dp0"
title Instrument Desk - Numerical Calculator
echo.
echo  INSTRUMENT DESK
echo  Your numerical computing workbench
echo.
if exist ".venv\Scripts\python.exe" goto dependencies

py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv .venv
    goto check_environment
)
py -3.13 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3.13 -m venv .venv
    goto check_environment
)
py -3.11 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -m venv .venv
    goto check_environment
)
python -c "import sys; sys.exit(0 if (3,11) <= sys.version_info[:2] < (3,14) else 1)" >nul 2>&1
if not errorlevel 1 (
    python -m venv .venv
    goto check_environment
)
echo Python 3.11, 3.12 or 3.13 is required. Python 3.12 is recommended.
echo Install 64-bit Python from python.org, then open this file again.
echo See README.md for help.
pause
exit /b 1

:check_environment
if not exist ".venv\Scripts\python.exe" (
    echo Could not create the Python environment. See the error above.
    pause
    exit /b 1
)

:dependencies
if exist ".venv\instrument-desk-requirements.txt" (
    fc /b requirements.txt ".venv\instrument-desk-requirements.txt" >nul 2>&1
    if not errorlevel 1 goto launch
)
echo Installing or updating the required packages. Internet is needed for setup.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Setup did not finish. Check your internet connection and try again.
    pause
    exit /b 1
)
copy /y requirements.txt ".venv\instrument-desk-requirements.txt" >nul

:launch
echo Opening the calculator in your browser...
echo Keep this window open while using the app. Press Ctrl+C here to stop.
echo If the browser does not open, visit http://localhost:8501
".venv\Scripts\python.exe" -m streamlit run app.py --server.headless=false
if errorlevel 1 pause
