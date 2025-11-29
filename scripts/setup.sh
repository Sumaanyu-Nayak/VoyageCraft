#!/bin/bash

# VoyageCraft Development Setup Script
# This script helps set up the development environment

set -e

echo "🌍 Setting up VoyageCraft development environment..."

# Check dependencies
echo "📋 Checking dependencies..."

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3.11+ is required but not installed."
    echo "Please install Python from https://python.org/"
    exit 1
fi

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is required but not installed."
    echo "Please install Docker from https://docker.com/"
    exit 1
fi

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is required but not installed."
    echo "Please install Docker Compose"
    exit 1
fi

echo "✅ All dependencies found!"

# Setup environment variables
echo "🔧 Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Created .env file from .env.example"
    echo "Please update the .env file with your configuration"
fi

# Setup frontend
echo "🎨 Setting up frontend..."
cd frontend
if [ ! -d node_modules ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi
cd ..

# Setup backend services
echo "🐍 Setting up backend services..."

services=("user-service" "destination-service" "booking-service" "recommendation-service" "notification-service")

for service in "${services[@]}"; do
    echo "Setting up $service..."
    cd "backend/services/$service"
    
    if [ ! -d venv ]; then
        echo "🐍 Creating virtual environment for $service..."
        python3 -m venv venv
    fi
    
    echo "📦 Installing dependencies for $service..."
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    
    cd ../../..
done

# Setup gateway
echo "🚪 Setting up GraphQL gateway..."
cd backend/gateway
if [ ! -d venv ]; then
    echo "🐍 Creating virtual environment for gateway..."
    python3 -m venv venv
fi

echo "📦 Installing dependencies for gateway..."
source venv/bin/activate
pip install -r requirements.txt
deactivate
cd ../..

# Setup database
echo "🗄️ Setting up database..."
echo "Starting PostgreSQL and Redis containers..."
docker-compose up -d postgres redis

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run database initialization
echo "🏗️ Initializing database..."
docker-compose exec postgres psql -U postgres -d voyagecraft -f /docker-entrypoint-initdb.d/init.sql || true

echo ""
echo "🎉 VoyageCraft development environment setup complete!"
echo ""
echo "🚀 To start the development servers:"
echo ""
echo "1. Start the backend services:"
echo "   docker-compose up -d"
echo ""
echo "2. Start the frontend development server:"
echo "   cd frontend && npm run dev"
echo ""
echo "3. Visit http://localhost:3000 to see the frontend"
echo "4. Visit http://localhost:8000/graphql for GraphQL playground"
echo ""
echo "📚 Check the README.md for more information!"