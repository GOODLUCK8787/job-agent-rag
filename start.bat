@echo off
setlocal
title Job Agent RAG

echo ============================================
echo   Job Agent RAG v0.9
echo ============================================
echo.

:: Check venv
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found.
    echo Please run install.bat first.
    pause
    exit /b 1
)

:: Check .env
if not exist ".env" (
    echo [WARNING] .env file not found.
    echo The server will use defaults, but some features may not work.
    echo.
)

:: Activate venv
call venv\Scripts\activate.bat

:: Start server
echo Starting FastAPI server...
echo.
start "" http://127.0.0.1:8000

echo Job Agent RAG started successfully.
echo.
echo   Server : http://127.0.0.1:8000
echo   Health : http://127.0.0.1:8000/health
echo.
echo Press Ctrl+C to stop the server.
echo ============================================
echo.

python main.py

pause
