"""
GraphQL Gateway - Main application with Strawberry GraphQL.
"""

import os
import logging
from contextlib import asynccontextmanager
from typing import Optional, List
import httpx
import strawberry
from strawberry.fastapi import GraphQLRouter
from strawberry.types import Info
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

# Import shared modules
import sys
sys.path.append("/app/shared")

from auth import AuthManager
from models import APIResponse, HealthCheck

# Import GraphQL schemas
from schemas import Query, Mutation
from context import get_context

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Service URLs
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8001")
DESTINATION_SERVICE_URL = os.getenv("DESTINATION_SERVICE_URL", "http://localhost:8002")
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://localhost:8003")
RECOMMENDATION_SERVICE_URL = os.getenv("RECOMMENDATION_SERVICE_URL", "http://localhost:8004")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://localhost:8005")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup
    logger.info("GraphQL Gateway started successfully")
    yield
    # Shutdown
    logger.info("GraphQL Gateway shut down")


# Create FastAPI app
app = FastAPI(
    title="VoyageCraft GraphQL Gateway",
    description="GraphQL API Gateway for VoyageCraft microservices",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create GraphQL schema
schema = strawberry.Schema(
    query=Query,
    mutation=Mutation
)

# Create GraphQL router
graphql_router = GraphQLRouter(
    schema,
    context_getter=get_context,
    graphiql=True  # Enable GraphiQL interface
)

# Add GraphQL route
app.include_router(graphql_router, prefix="/graphql")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    # Check if all services are healthy
    services_health = {}
    
    async with httpx.AsyncClient() as client:
        services = {
            "user-service": f"{USER_SERVICE_URL}/health",
            "destination-service": f"{DESTINATION_SERVICE_URL}/health",
            "booking-service": f"{BOOKING_SERVICE_URL}/health",
            "recommendation-service": f"{RECOMMENDATION_SERVICE_URL}/health",
            "notification-service": f"{NOTIFICATION_SERVICE_URL}/health",
        }
        
        for service_name, health_url in services.items():
            try:
                response = await client.get(health_url, timeout=5.0)
                services_health[service_name] = "healthy" if response.status_code == 200 else "unhealthy"
            except Exception as e:
                logger.warning(f"Health check failed for {service_name}: {e}")
                services_health[service_name] = "unhealthy"
    
    overall_status = "healthy" if all(status == "healthy" for status in services_health.values()) else "unhealthy"
    
    return {
        "service": "gateway",
        "status": overall_status,
        "timestamp": "2024-01-01T00:00:00Z",  # Use proper datetime
        "version": "1.0.0",
        "services": services_health
    }


# Schema introspection endpoint
@app.get("/schema")
async def get_schema():
    """Get GraphQL schema SDL."""
    return {"schema": str(schema)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)