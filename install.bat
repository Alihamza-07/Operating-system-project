@echo off
echo Installing required packages...
echo.

REM Go to script folder
cd /d "%~dp0"

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install packages
echo Installing pyautogui...
pip install pyautogui

echo Installing pillow...
pip install pillow

echo Installing opencv-python...
pip install opencv-python

echo Installing numpy...
pip install numpy

echo.
echo All packages installed successfully!
echo.
echo Now run: python screen_recorder.py
pause