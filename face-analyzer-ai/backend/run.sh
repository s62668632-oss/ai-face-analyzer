#!/bin/bash

# AI Face & Skin Analyzer - Production Setup & Run Script
# Face++ Edition v7.0

echo ""
echo "==============================================================================="
echo "🚀 AI FACE & SKIN ANALYZER - Production Setup & Deployment"
echo "==============================================================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python --version || { echo "❌ Python not found. Please install Python 3.9+"; exit 1; }

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
else
    echo "✓ Virtual environment exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/Scripts/activate 2>/dev/null || source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check .env file
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Create .env with:"
    echo "  FACEPP_API_KEY=your-key"
    echo "  FACEPP_API_SECRET=your-secret"
    echo "  LOG_LEVEL=INFO"
else
    echo "✓ .env file configured"
fi

# Run server
echo ""
echo "==============================================================================="
echo "🌐 Starting Server"
echo "==============================================================================="
echo ""
echo "📍 API will be available at:"
echo "   http://localhost:8000"
echo "   📚 Docs: http://localhost:8000/docs"
echo "   ✅ Health: http://localhost:8000/health"
echo ""
echo "Press CTRL+C to stop the server"
echo ""

python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
