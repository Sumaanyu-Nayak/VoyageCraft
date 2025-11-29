"""
Simplified Destination Service - Basic version for initial testing
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Optional, Dict, Any
import httpx
import os
from datetime import datetime
import asyncio
import asyncpg
from asyncpg import Pool

# Global database pool
db_pool: Optional[Pool] = None

async def get_database_url() -> str:
    """Get database URL from environment"""
    return os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@localhost:5432/voyagecraft"
    )

async def init_db_pool():
    """Initialize database connection pool"""
    global db_pool
    try:
        database_url = await get_database_url()
        db_pool = await asyncpg.create_pool(
            database_url,
            min_size=1,
            max_size=10,
            command_timeout=60
        )
        print("✅ Database pool initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize database pool: {e}")
        print("🔄 Running in mock mode without database")
        db_pool = None

async def close_db_pool():
    """Close database connection pool"""
    global db_pool
    if db_pool:
        await db_pool.close()
        print("✅ Database pool closed")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    print("🚀 Starting Destination Service...")
    await init_db_pool()
    print("🗺️  Destination Service ready")
    yield
    await close_db_pool()
    print("🗺️  Destination Service stopped")

# Create FastAPI app
app = FastAPI(
    title="VoyageCraft Destination Service",
    description="Service for managing destinations, cities, and points of interest",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "destination-service",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected" if db_pool else "disconnected"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "VoyageCraft Destination Service",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/destinations")
async def get_destinations(
    country: Optional[str] = None,
    limit: int = 10,
    offset: int = 0
):
    """Get destinations with optional filtering"""
    # Mock data for now
    destinations = [
        {
            "id": "dest-1",
            "name": "Paris",
            "country": "France",
            "description": "City of Light",
            "latitude": 48.8566,
            "longitude": 2.3522,
            "created_at": datetime.utcnow().isoformat()
        },
        {
            "id": "dest-2", 
            "name": "Tokyo",
            "country": "Japan",
            "description": "Modern metropolis",
            "latitude": 35.6762,
            "longitude": 139.6503,
            "created_at": datetime.utcnow().isoformat()
        }
    ]
    
    if country:
        destinations = [d for d in destinations if d["country"].lower() == country.lower()]
    
    return {
        "destinations": destinations[offset:offset+limit],
        "total": len(destinations),
        "limit": limit,
        "offset": offset
    }

@app.get("/destinations/{destination_id}")
async def get_destination(destination_id: str):
    """Get destination by ID"""
    # Mock data
    if destination_id == "dest-1":
        return {
            "id": "dest-1",
            "name": "Paris",
            "country": "France",
            "description": "The City of Light, known for its art, fashion, and culture",
            "latitude": 48.8566,
            "longitude": 2.3522,
            "created_at": datetime.utcnow().isoformat(),
            "weather": {
                "temperature": 18,
                "condition": "Partly Cloudy",
                "humidity": 65
            }
        }
    
    raise HTTPException(status_code=404, detail="Destination not found")

@app.get("/cities")
async def get_cities(
    country: Optional[str] = None,
    limit: int = 10,
    offset: int = 0
):
    """Get cities with optional filtering"""
    cities = [
        {
            "id": "city-1",
            "name": "Paris",
            "country": "France",
            "population": 2161000,
            "latitude": 48.8566,
            "longitude": 2.3522
        },
        {
            "id": "city-2",
            "name": "Tokyo", 
            "country": "Japan",
            "population": 13960000,
            "latitude": 35.6762,
            "longitude": 139.6503
        }
    ]
    
    if country:
        cities = [c for c in cities if c["country"].lower() == country.lower()]
    
    return {
        "cities": cities[offset:offset+limit],
        "total": len(cities),
        "limit": limit,
        "offset": offset
    }

@app.get("/search")
async def search_locations(
    query: str,
    limit: int = 10
):
    """Search for locations"""
    # Mock search results
    results = [
        {
            "id": "dest-1",
            "type": "destination",
            "name": "Paris",
            "country": "France",
            "latitude": 48.8566,
            "longitude": 2.3522,
            "relevance": 0.95
        }
    ]
    
    # Simple filtering
    filtered_results = [r for r in results if query.lower() in r["name"].lower()]
    
    return {
        "results": filtered_results[:limit],
        "total": len(filtered_results),
        "query": query
    }

@app.get("/weather/{destination_id}")
async def get_weather(destination_id: str):
    """Get weather for destination"""
    # Mock weather data
    return {
        "destination_id": destination_id,
        "temperature": 22,
        "condition": "Sunny",
        "humidity": 55,
        "wind_speed": 10,
        "forecast": [
            {"date": "2025-09-22", "temp_high": 25, "temp_low": 18, "condition": "Sunny"},
            {"date": "2025-09-23", "temp_high": 23, "temp_low": 16, "condition": "Cloudy"},
            {"date": "2025-09-24", "temp_high": 20, "temp_low": 14, "condition": "Rain"}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8002"))
    print(f"🚀 Starting Destination Service on port {port}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )