@echo off
REM Cloudflare R2 Uploader - Quick Start Setup Script (Windows)
REM This script automates the initial setup process

echo ========================================================================
echo              Cloudflare R2 Uploader - Quick Setup
echo ========================================================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python 3.7 or higher from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo Found: %PYTHON_VERSION%
echo.

REM Check if pip is installed
echo Checking pip installation...
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip is not installed!
    echo Please run: python -m ensurepip --upgrade
    pause
    exit /b 1
)
echo pip is available
echo.

REM Create config.py from template if it doesn't exist
echo Setting up configuration...
if exist config.py (
    echo WARNING: config.py already exists. Skipping creation.
) else (
    if exist config.example.py (
        copy config.example.py config.py >nul
        echo Created config.py from template
    ) else (
        echo ERROR: config.example.py not found!
        pause
        exit /b 1
    )
)
echo.

REM Install Python dependencies
echo Installing dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies!
    pause
    exit /b 1
)
echo Dependencies installed successfully
echo.

REM Display next steps
echo ========================================================================
echo                       Setup Complete!
echo ========================================================================
echo.
echo Next steps:
echo.
echo 1. Edit config.py with your R2 credentials:
echo    notepad config.py
echo.
echo 2. Get your credentials from Cloudflare:
echo    - Account ID: Found in R2 dashboard URL
echo    - API Token: R2 ^> Manage R2 API Tokens ^> Create API Token
echo    - Bucket Name: The name of your R2 bucket
echo.
echo 3. Upload a file:
echo    python r2_uploader.py yourfile.glb
echo.
echo 4. Get help:
echo    python r2_uploader.py --help
echo.
echo For detailed documentation, see README.md
echo.

REM Ask if user wants to open config.py now
set /p OPEN_CONFIG="Would you like to open config.py now? (Y/N): "
if /i "%OPEN_CONFIG%"=="Y" (
    notepad config.py
)

pause
