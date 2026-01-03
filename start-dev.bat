@echo off
echo 🏠 RENTAL PASSPORT - Starting Local Development Environment
echo ==================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+
    pause
    exit /b 1
)

REM Navigate to backend directory
cd backend

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing Python dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo ⚙️  Creating .env file from template...
    copy .env.example .env
    echo 📝 Please edit .env file with your configuration:
    echo    - Database URL
    echo    - JWT Secret Key  
    echo    - AWS S3 Credentials
    echo.
    pause
)

REM Start the backend server
echo 🚀 Starting backend server on http://localhost:8000
echo 📚 API Documentation: http://localhost:8000/api/docs
echo ❤️  Health Check: http://localhost:8000/api/health
echo.
echo Press Ctrl+C to stop the server
echo ==================================================

python main.py