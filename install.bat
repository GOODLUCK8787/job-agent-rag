@echo off
setlocal enabledelayedexpansion
title Job Agent RAG - Setup

echo ============================================
echo   Job Agent RAG - Installation
echo ============================================
echo.

:: Check Python
echo [1/4] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)
python --version
echo.

:: Create venv
echo [2/4] Creating virtual environment...
if exist "venv\" (
    echo venv already exists, skipping creation.
) else (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo venv created successfully.
)
echo.

:: Install dependencies
echo [3/4] Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    echo Try running: pip install -r requirements.txt
    pause
    exit /b 1
)
echo Dependencies installed successfully.
echo.

:: Check .env
echo [4/4] Checking .env configuration...
if not exist ".env" (
    echo [WARNING] .env file not found.
    echo Creating .env from template...
    (
        echo # DeepSeek LLM
        echo DEEPSEEK_API_KEY=sk-your-key-here
        echo DEEPSEEK_BASE_URL=https://api.deepseek.com
        echo DEEPSEEK_MODEL=deepseek-chat
        echo.
        echo # SiliconFlow Embedding
        echo EMBEDDING_API_KEY=sk-your-key-here
        echo EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
        echo EMBEDDING_MODEL=BAAI/bge-m3
        echo.
        echo # Server
        echo HOST=127.0.0.1
        echo PORT=8000
    ) > .env
    echo Please edit .env and add your API keys before starting:
    echo   notepad .env
) else (
    echo .env file found.
)
echo.

echo ============================================
echo   Installation complete!
echo.
echo   Next steps:
echo   1. Edit .env and add your API keys
echo   2. Run start.bat to launch the server
echo   3. Open http://127.0.0.1:8000
echo ============================================

pause
