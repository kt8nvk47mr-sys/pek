@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo   GenBI: Aluminum Procurement
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.11+
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found. Install Node.js 18+
    pause
    exit /b 1
)

REM Install backend dependencies
echo [1/5] Installing backend dependencies...
pip install -r requirements.txt -q 2>nul

REM Install frontend dependencies
echo [2/5] Installing frontend dependencies...
cd frontend
call npm install --silent
cd ..

REM Generate sample data
echo [3/5] Generating sample data...
python generate_data.py

REM Create database
echo [4/5] Creating database...
python scripts/create_full_db.py
if errorlevel 1 (
    echo [ERROR] Failed to create database
    pause
    exit /b 1
)

REM Start backend
echo [5/5] Starting servers...
echo.
echo ========================================
echo   Backend:  http://localhost:8000/docs
echo   Frontend: http://localhost:3000
echo ========================================
echo.

start "GenBI Backend" cmd /k "python -m uvicorn backend.main:app --reload --port 8000"
timeout /t 3 /nobreak >nul
start "GenBI Frontend" cmd /k "cd frontend && npm run dev"

echo Servers started! Open http://localhost:3000
pause
