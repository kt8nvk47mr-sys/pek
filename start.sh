#!/bin/bash
echo "========================================"
echo "  GenBI: Снабжение алюминия"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 не найден. Установите Python 3.11+"
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js не найден. Установите Node.js 18+"
    exit 1
fi

# Install backend dependencies
echo "[1/4] Установка зависимостей backend..."
pip install -r requirements.txt -q

# Install frontend dependencies
echo "[2/4] Установка зависимостей frontend..."
cd frontend
npm install --silent
cd ..

# Generate sample data
echo "[3/4] Генерация sample данных..."
python3 generate_data.py

# Start servers
echo "[4/4] Запуск серверов..."
echo ""
echo "========================================"
echo "  Backend:  http://localhost:8000/docs"
echo "  Frontend: http://localhost:3000"
echo "========================================"
echo ""

# Start backend in background
cd backend
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

# Wait for backend
sleep 3

# Start frontend
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "Серверы запущены! Откройте http://localhost:3000"
echo "Нажмите Ctrl+C для остановки"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
