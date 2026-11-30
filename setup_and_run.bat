@echo off
TITLE CineCut AI — Automated Movie Summary & Video Recap Generator
COLOR 0A

echo ===================================================================
echo  CineCut AI — Automated Movie Summary & Video Recap Generator
echo ===================================================================
echo.

:: 1. Check FFmpeg
where ffmpeg >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] FFmpeg was not found in your PATH!
    echo Please install FFmpeg using winget or chocolatey:
    echo   winget install Gyan.FFmpeg
    echo   or choco install ffmpeg
    pause
    exit /b 1
)
echo [OK] FFmpeg found.

:: 2. Check Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python 3 was not found in your PATH!
    echo Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)
echo [OK] Python found.

:: 3. Check Node.js & npm
where npm >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Node.js / npm was not found in your PATH!
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)
echo [OK] Node.js and npm found.

:: 4. Install backend dependencies
echo.
echo [1/3] Verifying Backend Dependencies...
python -m pip install -r backend\requirements.txt

:: 5. Install frontend dependencies
echo.
echo [2/3] Verifying Frontend Dependencies...
cd frontend
call npm install
cd ..

:: 6. Launch CineCut AI
echo.
echo [3/3] Launching CineCut AI Full-Stack Workstation...
python run_cinecut.py

pause
