@echo off
echo 🚀 Starting Vidlearn Educational Suite...

:: Check for .env file in flask.api
if not exist "flask.api\.env" (
    echo ⚠️  WARNING: flask.api\.env not found!
    echo Please create flask.api\.env and add:
    echo OPENAI_API_KEY=your_key_here
    echo.
)

:: Start Flask API (Engine)
echo Starting Backend Engine (Flask)...
start /B cmd /c "cd flask.api && python edu.py"

:: Wait a moment for Flask to boot
timeout /t 3 /nobreak > nul

:: Start Node.js Web App
echo Starting Web Dashboard (Node.js)...
start /B cmd /c "cd eduvid && node server.js"

echo.
echo ✅ Vidlearn is running!
echo 🌐 Dashboard: http://localhost:3000
echo ⚙️  API Engine: http://localhost:5000
echo.
echo Press Ctrl+C to stop both servers (or close this window).
pause
