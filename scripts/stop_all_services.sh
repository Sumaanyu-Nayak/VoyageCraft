#!/bin/bash

# VoyageCraft Complete Service Stop Script
# This script stops all running microservices including Node.js services

echo "🛑 Stopping All VoyageCraft Services..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to stop a service
stop_service() {
    local service_name=$1
    local pid_file="logs/${service_name,,}.pid"
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 "$pid" 2>/dev/null; then
            echo -e "${BLUE}🛑 Stopping $service_name (PID: $pid)...${NC}"
            kill "$pid"
            sleep 2
            
            # Force kill if still running
            if kill -0 "$pid" 2>/dev/null; then
                echo -e "${YELLOW}⚠️  Force stopping $service_name...${NC}"
                kill -9 "$pid"
            fi
            
            echo -e "${GREEN}✅ $service_name stopped${NC}"
        else
            echo -e "${YELLOW}⚠️  $service_name was not running${NC}"
        fi
        rm -f "$pid_file"
    else
        echo -e "${YELLOW}⚠️  No PID file for $service_name${NC}"
    fi
}

# Stop all services
echo -e "${BLUE}🔧 Stopping microservices...${NC}"

stop_service "Gateway"
stop_service "User-Service"
stop_service "Destination-Service"
stop_service "AI-Recommendation"
stop_service "Booking-Service"
stop_service "Notification-Service-Python"
stop_service "Notification-Service-Node"

# Also kill any remaining processes on our ports
echo -e "${BLUE}🔍 Checking for remaining processes...${NC}"

for port in 8000 8001 8002 8003 8004 8005 8006; do
    pid=$(lsof -ti:$port 2>/dev/null)
    if [ ! -z "$pid" ]; then
        echo -e "${YELLOW}⚠️  Killing process on port $port (PID: $pid)${NC}"
        kill -9 $pid 2>/dev/null
    fi
done

# Stop Node.js processes that might be running
echo -e "${BLUE}🟡 Stopping Node.js processes...${NC}"
pkill -f "node.*notification-service-node" 2>/dev/null || true
pkill -f "npm.*start" 2>/dev/null || true

# Stop Docker services if they were started by our script
echo -e "${BLUE}🐳 Stopping Docker services...${NC}"
docker-compose stop postgres redis 2>/dev/null || true

echo -e "${GREEN}🎉 All services stopped!${NC}"
echo ""
echo -e "${BLUE}💡 To restart services:${NC}"
echo "• All services: ./scripts/start_all_services.sh"
echo "• Python only: ./scripts/start_services.sh"
echo "• Node.js notification only: cd backend/services/notification-service-node && npm start"