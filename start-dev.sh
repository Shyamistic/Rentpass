#!/bin/bash

# RENTAL PASSPORT - Local Development Startup Script

echo "🏠 RENTAL PASSPORT - Starting Local Development Environment"
echo "=================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+"
    exit 1
fi

# Check if PostgreSQL is running
if ! command -v psql &> /dev/null; then
    echo "⚠️  PostgreSQL not found. Please install PostgreSQL"
    echo "   Ubuntu/Debian: sudo apt-get install postgresql postgresql-contrib"
    echo "   macOS: brew install postgresql"
    echo "   Windows: Download from https://www.postgresql.org/download/"
fi

# Navigate to backend directory
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your configuration:"
    echo "   - Database URL"
    echo "   - JWT Secret Key"
    echo "   - AWS S3 Credentials"
    echo ""
    read -p "Press Enter to continue after configuring .env file..."
fi

# Create database if it doesn't exist
echo "🗄️  Setting up database..."
createdb rental_passport 2>/dev/null || echo "Database already exists or PostgreSQL not running"

# Start the backend server
echo "🚀 Starting backend server on http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/api/docs"
echo "❤️  Health Check: http://localhost:8000/api/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=================================================="

python main.py