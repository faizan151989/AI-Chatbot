@echo off
REM CourseOptions AI Chatbot - Windows Deployment Script
REM This script helps automate the deployment process on Windows

echo ==================================================
echo CourseOptions AI Chatbot - Deployment Assistant
echo ==================================================
echo.

REM Check if running in backend directory
if not exist "requirements.txt" (
    echo [ERROR] Please run this script from the backend directory
    echo Usage: cd backend ^&^& deploy.bat
    pause
    exit /b 1
)

echo Step 1: Checking Prerequisites
echo ================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Python installed
    set PYTHON_CMD=python
) else (
    python3 --version >nul 2>&1
    if %errorlevel% == 0 (
        echo [OK] Python3 installed
        set PYTHON_CMD=python3
    ) else (
        echo [ERROR] Python not found!
        echo Please install Python from: https://www.python.org/downloads/
        pause
        exit /b 1
    )
)

REM Check pip
pip --version >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] pip installed
    set PIP_CMD=pip
) else (
    pip3 --version >nul 2>&1
    if %errorlevel% == 0 (
        echo [OK] pip3 installed
        set PIP_CMD=pip3
    ) else (
        echo [ERROR] pip not found!
        pause
        exit /b 1
    )
)

echo.
echo Step 2: Installing Dependencies
echo ================================
echo.

echo Installing Python packages...
%PIP_CMD% install -r requirements.txt

if %errorlevel% == 0 (
    echo [OK] All dependencies installed
) else (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 3: Environment Configuration
echo ==================================
echo.

REM Check if .env file exists
if not exist ".env" (
    echo [WARNING] .env file not found
    echo.
    set /p CLAUDE_API_KEY="Enter your Claude API key (from console.anthropic.com): "
    
    if "%CLAUDE_API_KEY%"=="" (
        echo [ERROR] API key is required
        pause
        exit /b 1
    )
    
    REM Create .env file
    echo CLAUDE_API_KEY=%CLAUDE_API_KEY% > .env
    echo FLASK_ENV=production >> .env
    echo FLASK_DEBUG=False >> .env
    
    echo [OK] Created .env file
) else (
    echo [OK] .env file already exists
)

echo.
echo Step 4: Loading Sample Data
echo ===========================
echo.

set /p LOAD_DATA="Do you want to load sample data now? (y/n): "

if /i "%LOAD_DATA%"=="y" (
    echo Loading sample data...
    %PYTHON_CMD% load_data.py
    
    if %errorlevel% == 0 (
        echo [OK] Sample data loaded successfully
    ) else (
        echo [WARNING] Sample data loading had issues (you can retry later)
    )
) else (
    echo [INFO] Skipping data loading (you can run 'python load_data.py' later)
)

echo.
echo Step 5: Testing Backend
echo =======================
echo.

set /p START_SERVER="Start backend server? (y/n): "

if /i "%START_SERVER%"=="y" (
    echo.
    echo Starting backend on http://localhost:5000
    echo Test health endpoint: http://localhost:5000/api/health
    echo.
    echo [OK] Press Ctrl+C to stop
    echo.
    
    %PYTHON_CMD% app.py
) else (
    echo.
    echo To start the server manually, run:
    echo   %PYTHON_CMD% app.py
)

echo.
echo ==================================================
echo [OK] Deployment assistant complete!
echo ==================================================
echo.
echo Next Steps:
echo 1. Start backend: %PYTHON_CMD% app.py
echo 2. Update frontend with your backend URL
echo 3. Deploy to Railway/Render for production
echo 4. Add chat widget to your website
echo.
echo For detailed instructions, see:
echo   - deployment\QUICK_START.md
echo   - deployment\SETUP_GUIDE.md
echo.
echo Happy deploying! 🚀
echo.
pause
