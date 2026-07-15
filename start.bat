@echo off
echo ========================================
echo   GenBI: Снабжение алюминия
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python не найден. Установите Python 3.11+
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js не найден. Установите Node.js 18+
    pause
    exit /b 1
)

REM Install backend dependencies
echo [1/4] Установка зависимостей backend...
pip install -r requirements.txt -q

REM Install frontend dependencies
echo [2/4] Установка зависимостей frontend...
cd frontend
call npm install --silent
cd ..

REM Generate sample data
echo [3/4] Генерация sample данных...
python generate_data.py

REM Start backend
echo [4/4] Запуск серверов...
echo.
echo ========================================
echo   Backend:  http://localhost:8000/docs
echo   Frontend: http://localhost:3000
echo ========================================
echo.

start "GenBI Backend" cmd /k "cd backend && uvicorn main:app --reload --port 8000"
timeout /t 3 /nobreak >nul
start "GenBI Frontend" cmd /k "cd frontend && npm run dev"

echo Серверы запущены! Откройте http://localhost:3000
pause
