"""
Destination Service - Simplified FastAPI application for destination management.
"""

import os
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.middleware.cors import CORSMiddleware
import asyncpg
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models
class DestinationResponse(BaseModel):
    id: int
    name: str
    country: str
    city: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class DestinationCreate(BaseModel):
    name: str
    country: str
    city: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    image_url: Optional[str] = None

class HealthCheck(BaseModel):
    status: str
    timestamp: datetime
    service: str = "destination-service"
    version: str = "1.0.0"

# Database connection
class DatabaseManager:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self.database_url = os.getenv(
            "DATABASE_URL", 
            "postgresql://postgres:postgres@localhost:5432/voyagecraft"
        )

    async def connect(self):
        """Create database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                self.database_url,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            print("✅ Destination Service database connected")
            
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            raise

    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            print("Database disconnected")

# Global database manager instance
db_manager = DatabaseManager()

async def get_database():
    """Dependency to get database connection"""
    if not db_manager.pool:
        await db_manager.connect()
    async with db_manager.pool.acquire() as conn:
        yield conn

async def check_database_health():
    """Check if database is healthy"""
    try:
        if not db_manager.pool:
            await db_manager.connect()
        async with db_manager.pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        return True
    except Exception:
        return False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting Destination Service...")
    try:
        await db_manager.connect()
        logger.info("✅ Destination Service started successfully")
    except Exception as e:
        logger.error(f"❌ Failed to start Destination Service: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Destination Service...")
    await db_manager.disconnect()
    logger.info("✅ Destination Service shut down successfully")

# Create FastAPI app
app = FastAPI(
    title="VoyageCraft Destination Service",
    description="Destination management and search service",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    db_healthy = await check_database_health()
    return HealthCheck(
        status="healthy" if db_healthy else "unhealthy",
        timestamp=datetime.utcnow()
    )

# Destination endpoints
@app.get("/destinations/search")
async def search_destinations(
    q: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50),
    conn: asyncpg.Connection = Depends(get_database)
):
    """Search destinations by name, country, or city"""
    try:
        rows = await conn.fetch(
            """
            SELECT * FROM destinations 
            WHERE name ILIKE $1 OR country ILIKE $1 OR city ILIKE $1
            ORDER BY 
                CASE 
                    WHEN name ILIKE $1 THEN 1
                    WHEN city ILIKE $1 THEN 2  
                    WHEN country ILIKE $1 THEN 3
                    ELSE 4
                END,
                name ASC
            LIMIT $2
            """,
            f"%{q}%", limit
        )
        
        destinations = [
            DestinationResponse(
                id=row['id'],
                name=row['name'],
                country=row['country'],
                city=row['city'],
                latitude=row['latitude'],
                longitude=row['longitude'],
                description=row['description'],
                image_url=row['image_url'],
                created_at=row['created_at']
            )
            for row in rows
        ]
        
        return destinations
        
    except Exception as e:
        logger.error(f"Search destinations error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search destinations"
        )

@app.get("/destinations", response_model=List[DestinationResponse])
async def get_destinations(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    country: Optional[str] = Query(None),
    conn: asyncpg.Connection = Depends(get_database)
):
    """Get list of destinations"""
    try:
        query = "SELECT * FROM destinations"
        params = []
        param_count = 0
        
        if country:
            param_count += 1
            query += f" WHERE country ILIKE ${param_count}"
            params.append(f"%{country}%")
        
        query += f" ORDER BY created_at DESC LIMIT ${param_count + 1} OFFSET ${param_count + 2}"
        params.extend([limit, offset])
        
        rows = await conn.fetch(query, *params)
        
        destinations = [
            DestinationResponse(
                id=row['id'],
                name=row['name'],
                country=row['country'],
                city=row['city'],
                latitude=row['latitude'],
                longitude=row['longitude'],
                description=row['description'],
                image_url=row['image_url'],
                created_at=row['created_at']
            )
            for row in rows
        ]
        
        return destinations
        
    except Exception as e:
        logger.error(f"Get destinations error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get destinations"
        )

@app.get("/destinations/{destination_id}", response_model=DestinationResponse)
async def get_destination(
    destination_id: int,
    conn: asyncpg.Connection = Depends(get_database)
):
    """Get a specific destination"""
    try:
        row = await conn.fetchrow(
            "SELECT * FROM destinations WHERE id = $1", destination_id
        )
        
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Destination not found"
            )
        
        return DestinationResponse(
            id=row['id'],
            name=row['name'],
            country=row['country'],
            city=row['city'],
            latitude=row['latitude'],
            longitude=row['longitude'],
            description=row['description'],
            image_url=row['image_url'],
            created_at=row['created_at']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get destination error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get destination"
        )

@app.post("/destinations", response_model=DestinationResponse)
async def create_destination(
    destination_data: DestinationCreate,
    conn: asyncpg.Connection = Depends(get_database)
):
    """Create a new destination"""
    try:
        destination_id = await conn.fetchval(
            """
            INSERT INTO destinations (name, country, city, latitude, longitude, description, image_url)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING id
            """,
            destination_data.name, destination_data.country, destination_data.city,
            destination_data.latitude, destination_data.longitude,
            destination_data.description, destination_data.image_url
        )
        
        # Get created destination
        row = await conn.fetchrow(
            "SELECT * FROM destinations WHERE id = $1", destination_id
        )
        
        return DestinationResponse(
            id=row['id'],
            name=row['name'],
            country=row['country'],
            city=row['city'],
            latitude=row['latitude'],
            longitude=row['longitude'],
            description=row['description'],
            image_url=row['image_url'],
            created_at=row['created_at']
        )
        
    except Exception as e:
        logger.error(f"Create destination error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create destination"
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("DESTINATION_SERVICE_PORT", "8002"))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )