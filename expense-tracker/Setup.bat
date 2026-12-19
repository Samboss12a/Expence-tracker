@echo off
setlocal
cd /d "%~dp0"
echo Smart Expense Tracker - one-time setup
echo.
where py >nul 2>nul
if not errorlevel 1 (
    set "PYTHON=py -3"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python 3 was not found. Install Python 3 and run setup again.
        pause
        exit /b 1
    )
    set "PYTHON=python"
)
if not exist ".venv\Scripts\python.exe" (
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo Could not create the Python environment.
        pause
        exit /b 1
    )
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Setup failed. Check your internet connection and try again.
    pause
    exit /b 1
)
echo.
echo Setup complete. Double-click Run Tracker.bat to start.
pause
