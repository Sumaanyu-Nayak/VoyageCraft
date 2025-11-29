#!/bin/bash

# VoyageCraft Service Startup Script
# This script starts all microservices for development

echo "🚀 Starting VoyageCraft Services..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${RED}❌ .env file not found!${NC}"
    echo -e "${YELLOW}💡 Copy .env.example to .env and add your API keys${NC}"
    echo "cp .env.example .env"
    exit 1
fi

# Check if conda environment exists
if ! conda env list | grep -q "voyagecraft"; then
    echo -e "${RED}❌ Conda environment 'voyagecraft' not found!${NC}"
    echo -e "${YELLOW}💡 Create the environment first:${NC}"
    echo "conda env create -f environment.yml"
    exit 1
fi

# Activate conda environment
echo -e "${BLUE}🔧 Activating conda environment...${NC}"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate voyagecraft

# Check if PostgreSQL and Redis are running
echo -e "${BLUE}🔍 Checking database services...${NC}"
if ! pgrep -x "postgres" > /dev/null && ! docker ps | grep -q "postgres"; then
    echo -e "${YELLOW}⚠️  PostgreSQL not detected. Starting with Docker...${NC}"
    docker-compose up -d postgres
    sleep 3
fi

if ! pgrep -x "redis-server" > /dev/null && ! docker ps | grep -q "redis"; then
    echo -e "${YELLOW}⚠️  Redis not detected. Starting with Docker...${NC}"
    docker-compose up -d redis
    sleep 2
fi

# Function to start a service
start_service() {
    local service_name=$1
    local service_port=$2
    local service_path=$3
    
    echo -e "${BLUE}🚀 Starting $service_name on port $service_port...${NC}"
    
    cd "$service_path"
    
    # Start the service in background
    if [ "$service_name" = "Gateway" ]; then
        python main.py > "../logs/gateway.log" 2>&1 &
    else
        python main.py > "../logs/${service_name,,}.log" 2>&1 &
    fi
    
    local pid=$!
    echo $pid > "../logs/${service_name,,}.pid"
    
    cd - > /dev/null
    
    # Wait a moment and check if service started
    sleep 2
    if kill -0 $pid 2>/dev/null; then
        echo -e "${GREEN}✅ $service_name started successfully (PID: $pid)${NC}"
    else
        echo -e "${RED}❌ Failed to start $service_name${NC}"
    fi
}

# Create logs directory
mkdir -p logs

# Start all microservices
echo -e "${BLUE}🏗️  Starting microservices...${NC}"

start_service "User-Service" "8001" "backend/services/user-service"
start_service "Destination-Service" "8002" "backend/services/destination-service"
start_service "AI-Recommendation" "8003" "backend/services/recommendation-service"
start_service "Booking-Service" "8004" "backend/services/booking-service"
start_service "Notification-Service" "8005" "backend/services/notification-service"

# Wait a bit for services to initialize
echo -e "${YELLOW}⏳ Waiting for services to initialize...${NC}"
sleep 5

# Start GraphQL Gateway
echo -e "${BLUE}🌐 Starting GraphQL Gateway...${NC}"
start_service "Gateway" "8000" "backend/gateway"

# Wait for gateway to start
sleep 3

echo -e "${GREEN}🎉 All services started!${NC}"
echo ""
echo -e "${BLUE}📋 Service Status:${NC}"
echo -e "🔐 User Service:        http://localhost:8001"
echo -e "🏝️  Destination Service: http://localhost:8002"
echo -e "🤖 AI Recommendation:   http://localhost:8003"
echo -e "✈️  Booking Service:     http://localhost:8004"
echo -e "📧 Notification Service: http://localhost:8005"
echo -e "🌐 GraphQL Gateway:     http://localhost:8000"
echo ""
echo -e "${YELLOW}💡 Next steps:${NC}"
echo "1. Start the frontend: cd frontend && npm run dev"
echo "2. Visit: http://localhost:5173"
echo "3. Test APIs: python test_api_keys.py"
echo ""
echo -e "${BLUE}📝 Logs location: logs/ directory${NC}"
echo -e "${BLUE}🛑 Stop services: ./scripts/stop_services.sh${NC}"