"""
Destination Service - Manages destinations, cities, points of interest, and location-based data
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Optional
import httpx
import os
from datetime import datetime
import asyncio

from repositories import DestinationRepository
from services import DestinationService
from schemas import (
    DestinationResponse, CityResponse, POIResponse,
    DestinationCreate, CityCreate, POICreate,
    SearchFilters, LocationSearch
)

# Simple standalone database connection for now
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
        db_pool = None

async def close_db_pool():
    """Close database connection pool"""
    global db_pool
    if db_pool:
        await db_pool.close()
        print("✅ Database pool closed")

async def get_db_connection():
    """Get database connection from pool"""
    if db_pool is None:
        raise HTTPException(status_code=500, detail="Database not available")
    return await db_pool.acquire()

async def release_db_connection(connection):
    """Release database connection back to pool"""
    if db_pool and connection:
        await db_pool.release(connection)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    print("🚀 Starting Destination Service...")
    await init_db_pool()
    print("🗺️  Destination Service connected to database")
    yield
    await close_db_pool()
    print("🗺️  Destination Service disconnected from database")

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

# Simple database dependency
async def get_db():
    """Database dependency for FastAPI"""
    if db_pool is None:
        raise HTTPException(status_code=500, detail="Database not available")
    
    connection = await db_pool.acquire()
    try:
        yield connection
    finally:
        await db_pool.release(connection)

# Simple auth dependency (for now, just return a test user ID)
async def get_current_user_id() -> str:
    """Simple auth dependency - replace with real auth later"""
    return "test-user-123"

# Initialize repositories and services - we'll initialize them in endpoints for now
# destination_repository = DestinationRepository(db_manager)
# destination_service = DestinationService(destination_repository)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "destination-service",
        "timestamp": datetime.utcnow().isoformat()
    }

# Destination endpoints
@app.get("/destinations", response_model=List[DestinationResponse])
async def get_destinations(
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    search: Optional[str] = Query(default=None),
    continent: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None)
):
    """Get destinations with optional filtering"""
    filters = SearchFilters(
        search=search,
        continent=continent,
        country=country,
        category=category,
        limit=limit,
        offset=offset
    )
    
    destinations = await destination_service.get_destinations(filters)
    return destinations

@app.get("/destinations/{destination_id}", response_model=DestinationResponse)
async def get_destination(destination_id: int):
    """Get destination by ID"""
    destination = await destination_service.get_destination_by_id(destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    return destination

@app.post("/destinations", response_model=DestinationResponse)
async def create_destination(
    destination_data: DestinationCreate,
    current_user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Create a new destination (admin only)"""
    # For now, allow any authenticated user. In production, add admin check
    destination = await destination_service.create_destination(destination_data)
    return destination

# City endpoints
@app.get("/cities", response_model=List[CityResponse])
async def get_cities(
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    search: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    destination_id: Optional[int] = Query(default=None)
):
    """Get cities with optional filtering"""
    filters = SearchFilters(
        search=search,
        country=country,
        destination_id=destination_id,
        limit=limit,
        offset=offset
    )
    
    cities = await destination_service.get_cities(filters)
    return cities

@app.get("/cities/{city_id}", response_model=CityResponse)
async def get_city(city_id: int):
    """Get city by ID"""
    city = await destination_service.get_city_by_id(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return city

@app.post("/cities", response_model=CityResponse)
async def create_city(
    city_data: CityCreate,
    current_user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Create a new city"""
    city = await destination_service.create_city(city_data)
    return city

# Points of Interest endpoints
@app.get("/cities/{city_id}/pois", response_model=List[POIResponse])
async def get_city_pois(
    city_id: int,
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None)
):
    """Get points of interest for a city"""
    pois = await destination_service.get_city_pois(
        city_id, category, search, limit, offset
    )
    return pois

@app.get("/pois/{poi_id}", response_model=POIResponse)
async def get_poi(poi_id: int):
    """Get point of interest by ID"""
    poi = await destination_service.get_poi_by_id(poi_id)
    if not poi:
        raise HTTPException(status_code=404, detail="Point of interest not found")
    return poi

@app.post("/pois", response_model=POIResponse)
async def create_poi(
    poi_data: POICreate,
    current_user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Create a new point of interest"""
    poi = await destination_service.create_poi(poi_data)
    return poi

# Search endpoints
@app.post("/search/location")
async def search_by_location(location_search: LocationSearch):
    """Search destinations, cities, and POIs by geographic location"""
    results = await destination_service.search_by_location(location_search)
    return results

@app.get("/search/autocomplete")
async def autocomplete_search(
    query: str = Query(..., min_length=2),
    limit: int = Query(default=10, le=20)
):
    """Autocomplete search for destinations, cities, and POIs"""
    results = await destination_service.autocomplete_search(query, limit)
    return results

# External API integration endpoints
@app.get("/destinations/{destination_id}/weather")
async def get_destination_weather(destination_id: int):
    """Get current weather for a destination"""
    weather = await destination_service.get_destination_weather(destination_id)
    return weather

@app.get("/cities/{city_id}/attractions")
async def get_city_attractions(city_id: int):
    """Get popular attractions for a city from external APIs"""
    attractions = await destination_service.get_external_attractions(city_id)
    return attractions

@app.get("/destinations/{destination_id}/photos")
async def get_destination_photos(
    destination_id: int,
    limit: int = Query(default=10, le=50)
):
    """Get photos for a destination from external APIs"""
    photos = await destination_service.get_destination_photos(destination_id, limit)
    return photos

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)