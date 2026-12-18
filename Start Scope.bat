@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Scope

echo.
echo   Scope - Discover / Develop / Succeed
echo   ===================================
echo.

if not exist "backend\requirements.txt" (
    echo [ERROR] backend\requirements.txt was not found.
    echo Put this file in the main Scope folder and try again.
    echo.
    pause
    exit /b 1
)

rem ---- Find a real Python 3 ----
set "PY="
py -3 --version >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if not defined PY (
    python --version >nul 2>&1
    if not errorlevel 1 set "PY=python"
)
if not defined PY (
    echo [ERROR] Python 3.10+ was not found.
    echo Install it from https://www.python.org/downloads/
    echo and tick "Add Python to PATH" during setup.
    echo.
    pause
    exit /b 1
)

rem ---- Private virtual environment ----
if not exist ".venv\Scripts\python.exe" (
    echo Creating the virtual environment ^(.venv^) - first run only...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Could not create the virtual environment.
        echo Delete the .venv folder and try again.
        echo.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] Could not activate .venv.
    echo.
    pause
    exit /b 1
)

rem ---- Dependencies ----
echo Checking dependencies...
python -m pip install --disable-pip-version-check -r backend\requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Installing dependencies failed.
    echo Check your internet connection, then run this file again.
    echo.
    pause
    exit /b 1
)

rem ---- Local-only secrets file (never upload it) ----
if not exist "backend\.env" (
    copy /y "backend\.env.example" "backend\.env" >nul
    echo Created backend\.env - add your API keys there for AI features.
)

echo.
echo Starting Scope at http://localhost:8000 ...
echo Close this window to stop the app.
echo.
python run.py --open
if errorlevel 1 (
    echo.
    echo [ERROR] Scope stopped with an error. See the message above.
)

echo.
echo Scope has stopped.
pause
exit /b 0
