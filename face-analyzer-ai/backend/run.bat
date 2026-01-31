@echo off
REM AI Face & Skin Analyzer - Production Setup & Run Script
REM Face++ Edition v7.0

echo.
echo ===============================================================================
echo 🚀 AI FACE ^& SKIN ANALYZER - Production Setup ^& Deployment
echo ===============================================================================
echo.

REM Check Python version
echo 📋 Checking Python version...
python --version >nul 2>&1 || (echo ❌ Python not found. Please install Python 3.9+ & exit /b 1)

REM Create virtual environment if not exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
) else (
    echo ✓ Virtual environment exists
)

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Check .env file
if not exist ".env" (
    echo ⚠️  .env file not found!
    echo Create .env with:
    echo   FACEPP_API_KEY=your-key
    echo   FACEPP_API_SECRET=your-secret
    echo   LOG_LEVEL=INFO
) else (
    echo ✓ .env file configured
)

REM Run server
echo.
echo ===============================================================================
echo 🌐 Starting Server
echo ===============================================================================
echo.
echo 📍 API will be available at:
echo    http://localhost:8000
echo    📚 Docs: http://localhost:8000/docs
echo    ✅ Health: http://localhost:8000/health
echo.
echo Press CTRL+C to stop the server
echo.

python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload

pause
