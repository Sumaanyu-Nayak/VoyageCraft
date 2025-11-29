#!/bin/bash

# VoyageCraft Complete Service Startup Script
# This script starts all microservices including the Node.js notification service

echo "🚀 Starting VoyageCraft Complete Platform..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${RED}❌ .env file not found!${NC}"
    echo -e "${YELLOW}💡 Copy .env.example to .env and add your API keys${NC}"
    echo "cp .env.example .env"
    exit 1
fi

# Function to start a service
start_service() {
    local service_name=$1
    local service_port=$2
    local service_path=$3
    local service_type=$4  # "python" or "node"
    
    echo -e "${BLUE}🚀 Starting $service_name on port $service_port...${NC}"
    
    cd "$service_path"
    
    # Start the service based on type
    if [ "$service_type" = "node" ]; then
        # Node.js service
        if [ ! -d "node_modules" ]; then
            echo -e "${YELLOW}📦 Installing Node.js dependencies for $service_name...${NC}"
            npm install > /dev/null 2>&1
        fi
        npm start > "../../../logs/${service_name,,}.log" 2>&1 &
    else
        # Python service
        python main.py > "../../../logs/${service_name,,}.log" 2>&1 &
    fi
    
    local pid=$!
    echo $pid > "../../../logs/${service_name,,}.pid"
    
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

# Check if conda environment exists for Python services
if ! conda env list | grep -q "voyagecraft"; then
    echo -e "${YELLOW}⚠️  Conda environment 'voyagecraft' not found!${NC}"
    echo -e "${BLUE}🔧 Creating conda environment...${NC}"
    conda env create -f environment.yml
fi

# Activate conda environment for Python services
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

# Check Node.js version
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found! Please install Node.js 16+ for the notification service${NC}"
    exit 1
fi

NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    echo -e "${YELLOW}⚠️  Node.js version is $NODE_VERSION. Recommended: 16+${NC}"
fi

echo -e "${BLUE}🏗️  Starting microservices...${NC}"

# Start Python microservices
start_service "User-Service" "8001" "backend/services/user-service" "python"
start_service "Destination-Service" "8002" "backend/services/destination-service" "python"
start_service "AI-Recommendation" "8003" "backend/services/recommendation-service" "python"
start_service "Booking-Service" "8004" "backend/services/booking-service" "python"

# Start original Python notification service
start_service "Notification-Service-Python" "8005" "backend/services/notification-service" "python"

# Start Node.js notification service
start_service "Notification-Service-Node" "8006" "backend/services/notification-service-node" "node"

# Wait a bit for services to initialize
echo -e "${YELLOW}⏳ Waiting for services to initialize...${NC}"
sleep 5

# Start GraphQL Gateway
echo -e "${CYAN}🌐 Starting GraphQL Gateway...${NC}"
start_service "Gateway" "8000" "backend/gateway" "python"

# Wait for gateway to start
sleep 3

echo -e "${GREEN}🎉 All services started!${NC}"
echo ""
echo -e "${BLUE}📋 Service Status:${NC}"
echo -e "🔐 User Service:               http://localhost:8001"
echo -e "🏝️  Destination Service:        http://localhost:8002"
echo -e "🤖 AI Recommendation:          http://localhost:8003"
echo -e "✈️  Booking Service:            http://localhost:8004"
echo -e "📧 Notification Service (Python): http://localhost:8005"
echo -e "📧 Notification Service (Node):   http://localhost:8006"
echo -e "🌐 GraphQL Gateway:            http://localhost:8000"
echo ""
echo -e "${CYAN}💌 Email Options:${NC}"
echo -e "• Python FastAPI service (port 8005) - SendGrid, Twilio, Firebase"
echo -e "• Node.js Express service (port 8006) - Nodemailer (Gmail, SendGrid, SMTP)"
echo ""
echo -e "${YELLOW}💡 Next steps:${NC}"
echo "1. Test API keys: python scripts/test_api_keys.py"
echo "2. Start the frontend: cd frontend && npm run dev"
echo "3. Visit: http://localhost:5173"
echo ""
echo -e "${BLUE}📧 Test Nodemailer service:${NC}"
echo "curl -X GET http://localhost:8006/health"
echo ""
echo -e "${BLUE}📝 Logs location: logs/ directory${NC}"
echo -e "${BLUE}🛑 Stop services: ./scripts/stop_all_services.sh${NC}"