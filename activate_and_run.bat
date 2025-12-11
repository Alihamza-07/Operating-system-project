@echo off
echo Activating virtual environment and running app...
echo.

cd /d "%~dp0"

REM Check if venv exists
if not exist "venv" (
    echo ERROR: Virtual environment not found!
    echo Please run install.bat first
    pause
    exit /b 1
)

REM Activate
call venv\Scripts\activate.bat

REM Run app
python screen_recorder.py

REM Pause after app closes
echo.
echo App closed.
pause