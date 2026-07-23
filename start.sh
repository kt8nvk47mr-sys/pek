#!/bin/bash
echo "========================================"
echo "  GenBI: Aluminum Procurement"
echo "========================================"
echo ""

# Resolve script directory
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 not found. Install Python 3.11+"
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js not found. Install Node.js 18+"
    exit 1
fi

# Install backend dependencies
echo "[1/5] Installing backend dependencies..."
pip3 install -r requirements.txt -q 2>/dev/null

# Install frontend dependencies
echo "[2/5] Installing frontend dependencies..."
cd frontend
npm install --silent
cd ..

# Generate sample data
echo "[3/5] Generating sample data..."
python3 generate_data.py

# Create database
echo "[4/5] Creating database..."
python3 scripts/create_full_db.py
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to create database"
    exit 1
fi

# Start servers
echo "[5/5] Starting servers..."
echo ""
echo "========================================"
echo "  Backend:  http://localhost:8000/docs"
echo "  Frontend: http://localhost:3000"
echo "========================================"
echo ""

# Start backend in background (from project root for correct imports)
python3 -m uvicorn backend.main:app --reload --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "Servers started! Open http://localhost:3000"
echo "Press Ctrl+C to stop"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
