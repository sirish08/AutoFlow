#!/bin/bash
# AutoFlow — Local Workflow Automation App
# Start script: launches both backend and frontend

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "============================================"
echo "  AutoFlow — Workflow Automation Platform"
echo "============================================"
echo ""

# --- Backend Setup ---
echo "[1/4] Setting up Python backend..."
cd "$SCRIPT_DIR/backend"

if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
echo "  Installing dependencies..."
pip install -r requirements.txt --quiet

# --- Frontend Setup ---
echo "[2/4] Setting up React frontend..."
cd "$SCRIPT_DIR/frontend"

if [ ! -d "node_modules" ]; then
    echo "  Installing npm packages..."
    npm install --silent
fi

# --- Start Backend ---
echo "[3/4] Starting backend on http://localhost:8000 ..."
cd "$SCRIPT_DIR/backend"
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo "  Backend PID: $BACKEND_PID"

# Wait for backend to be ready
echo "  Waiting for backend to be ready..."
for i in $(seq 1 30); do
    if curl -s http://localhost:8000/api/nodes/registry > /dev/null 2>&1; then
        echo "  Backend is ready!"
        break
    fi
    sleep 1
done

# --- Start Frontend ---
echo "[4/4] Starting frontend on http://localhost:5173 ..."
cd "$SCRIPT_DIR/frontend"
npm run dev &
FRONTEND_PID=$!
echo "  Frontend PID: $FRONTEND_PID"

echo ""
echo "============================================"
echo "  AutoFlow is running!"
echo "  Frontend: http://localhost:5173"
echo "  Backend:  http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo "============================================"
echo ""
echo "Press Ctrl+C to stop both servers."

# Trap Ctrl+C and kill both
trap "echo 'Shutting down...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

wait
