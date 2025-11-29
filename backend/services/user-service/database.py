"""
Simple database connection for User Service
"""

import os
import asyncio
import asyncpg
from typing import Optional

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
            
            # Create tables if they don't exist
            await self.create_tables()
            print("✅ Database connected successfully")
            
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            raise

    async def create_tables(self):
        """Create necessary tables"""
        if not self.pool:
            return
            
        async with self.pool.acquire() as conn:
            # Create users table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    first_name VARCHAR(100) NOT NULL,
                    last_name VARCHAR(100) NOT NULL,
                    phone VARCHAR(20),
                    role VARCHAR(20) DEFAULT 'user',
                    is_active BOOLEAN DEFAULT true,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Create user preferences table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    budget_range JSONB,
                    travel_style VARCHAR(100),
                    accommodation_type VARCHAR(100),
                    interests JSONB,
                    dietary_restrictions JSONB,
                    accessibility_needs JSONB,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)

    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            print("Database disconnected")

    async def get_connection(self):
        """Get a database connection from the pool"""
        if not self.pool:
            await self.connect()
        return self.pool.acquire()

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