@echo off
REM AutoFlow — Local Workflow Automation App
REM Start script for Windows

echo ============================================
echo   AutoFlow — Workflow Automation Platform
echo ============================================
echo.

REM --- Backend Setup ---
echo [1/4] Setting up Python backend...
cd /d "%~dp0backend"

if not exist "venv" (
    echo   Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat
echo   Installing dependencies...
pip install -r requirements.txt --quiet

REM --- Frontend Setup ---
echo [2/4] Setting up React frontend...
cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo   Installing npm packages...
    npm install --silent
)

REM --- Start Backend ---
echo [3/4] Starting backend on http://localhost:8000 ...
cd /d "%~dp0backend"
call venv\Scripts\activate.bat
start /B uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

REM Wait a few seconds for backend
timeout /t 5 /nobreak > nul

REM --- Start Frontend ---
echo [4/4] Starting frontend on http://localhost:5173 ...
cd /d "%~dp0frontend"
start /B npm run dev

echo.
echo ============================================
echo   AutoFlow is running!
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo ============================================
echo.
echo Press Ctrl+C to stop.

pause
