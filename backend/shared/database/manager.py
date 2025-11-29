"""
Shared database connection and utilities for VoyageCraft microservices.
"""

import os
import asyncio
from typing import Optional, Any, Dict
from contextlib import asynccontextmanager
import asyncpg
from asyncpg import Pool, Connection
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, database_url: str, schema: str = "public", min_size: int = 1, max_size: int = 10):
        self.database_url = database_url
        self.schema = schema
        self.min_size = min_size
        self.max_size = max_size
        self.pool: Optional[Pool] = None
    
    async def initialize(self) -> None:
        """Initialize the database connection pool."""
        try:
            self.pool = await asyncpg.create_pool(
                self.database_url,
                min_size=self.min_size,
                max_size=self.max_size,
                server_settings={
                    'application_name': 'voyagecraft',
                    'search_path': f'{self.schema},public'
                }
            )
            logger.info(f"Database pool initialized for schema: {self.schema}")
        except Exception as e:
            logger.error(f"Failed to initialize database pool: {e}")
            raise
    
    async def close(self) -> None:
        """Close the database connection pool."""
        if self.pool:
            await self.pool.close()
            logger.info("Database pool closed")
    
    @asynccontextmanager
    async def get_connection(self):
        """Get a database connection from the pool."""
        if not self.pool:
            raise RuntimeError("Database pool not initialized")
        
        async with self.pool.acquire() as connection:
            try:
                yield connection
            except Exception as e:
                logger.error(f"Database operation failed: {e}")
                raise
    
    async def execute_query(self, query: str, *args) -> Any:
        """Execute a query and return results."""
        async with self.get_connection() as conn:
            return await conn.fetch(query, *args)
    
    async def execute_one(self, query: str, *args) -> Optional[Dict]:
        """Execute a query and return a single result."""
        async with self.get_connection() as conn:
            result = await conn.fetchrow(query, *args)
            return dict(result) if result else None
    
    async def execute_command(self, query: str, *args) -> str:
        """Execute a command (INSERT, UPDATE, DELETE) and return status."""
        async with self.get_connection() as conn:
            return await conn.execute(query, *args)
    
    async def transaction(self):
        """Start a database transaction."""
        if not self.pool:
            raise RuntimeError("Database pool not initialized")
        
        return self.pool.acquire()


# Singleton instance
_db_managers: Dict[str, DatabaseManager] = {}


def get_database_manager(schema: str) -> DatabaseManager:
    """Get or create a database manager for the specified schema."""
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/voyagecraft")
    
    if schema not in _db_managers:
        _db_managers[schema] = DatabaseManager(database_url=database_url, schema=schema)
    
    return _db_managers[schema]


async def initialize_all_databases():
    """Initialize all database managers."""
    for manager in _db_managers.values():
        await manager.initialize()


async def close_all_databases():
    """Close all database managers."""
    for manager in _db_managers.values():
        await manager.close()


# Health check utilities
async def check_database_health(schema: str = "public") -> bool:
    """Check if the database is healthy."""
    try:
        db = get_database_manager(schema)
        if not db.pool:
            await db.initialize()
        
        result = await db.execute_one("SELECT 1 as healthy")
        return result is not None and result.get("healthy") == 1
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False


# Migration utilities
async def run_migrations(schema: str, migrations_dir: str):
    """Run database migrations for a specific schema."""
    import os
    import glob
    
    db = get_database_manager(schema)
    if not db.pool:
        await db.initialize()
    
    migration_files = sorted(glob.glob(os.path.join(migrations_dir, "*.sql")))
    
    for migration_file in migration_files:
        logger.info(f"Running migration: {migration_file}")
        with open(migration_file, 'r') as f:
            migration_sql = f.read()
        
        try:
            await db.execute_command(migration_sql)
            logger.info(f"Migration completed: {migration_file}")
        except Exception as e:
            logger.error(f"Migration failed: {migration_file}, Error: {e}")
            raise


# Utility functions for common database operations
class BaseRepository:
    """Base repository class with common database operations."""
    
    def __init__(self, schema: str, table: str):
        self.db = get_database_manager(schema)
        self.table = table
        self.schema = schema
    
    async def find_by_id(self, item_id: str) -> Optional[Dict]:
        """Find a record by ID."""
        query = f"SELECT * FROM {self.schema}.{self.table} WHERE id = $1"
        return await self.db.execute_one(query, item_id)
    
    async def find_all(self, limit: int = 100, offset: int = 0) -> list:
        """Find all records with pagination."""
        query = f"SELECT * FROM {self.schema}.{self.table} ORDER BY created_at DESC LIMIT $1 OFFSET $2"
        results = await self.db.execute_query(query, limit, offset)
        return [dict(row) for row in results]
    
    async def create(self, data: Dict) -> Dict:
        """Create a new record."""
        columns = list(data.keys())
        placeholders = [f"${i+1}" for i in range(len(columns))]
        values = list(data.values())
        
        query = f"""
            INSERT INTO {self.schema}.{self.table} ({', '.join(columns)})
            VALUES ({', '.join(placeholders)})
            RETURNING *
        """
        
        result = await self.db.execute_one(query, *values)
        return dict(result) if result else {}
    
    async def update(self, item_id: str, data: Dict) -> Optional[Dict]:
        """Update a record by ID."""
        if not data:
            return await self.find_by_id(item_id)
        
        columns = list(data.keys())
        set_clause = [f"{col} = ${i+2}" for i, col in enumerate(columns)]
        values = [item_id] + list(data.values())
        
        query = f"""
            UPDATE {self.schema}.{self.table}
            SET {', '.join(set_clause)}, updated_at = CURRENT_TIMESTAMP
            WHERE id = $1
            RETURNING *
        """
        
        result = await self.db.execute_one(query, *values)
        return dict(result) if result else None
    
    async def delete(self, item_id: str) -> bool:
        """Delete a record by ID."""
        query = f"DELETE FROM {self.schema}.{self.table} WHERE id = $1"
        result = await self.db.execute_command(query, item_id)
        return result.split()[-1] == "1"  # Check if one row was affected
    
    async def count(self, filters: Optional[Dict] = None) -> int:
        """Count records with optional filters."""
        if filters:
            where_clause = " AND ".join([f"{k} = ${i+1}" for i, k in enumerate(filters.keys())])
            query = f"SELECT COUNT(*) as count FROM {self.schema}.{self.table} WHERE {where_clause}"
            result = await self.db.execute_one(query, *filters.values())
        else:
            query = f"SELECT COUNT(*) as count FROM {self.schema}.{self.table}"
            result = await self.db.execute_one(query)
        
        return result.get("count", 0) if result else 0
    
    async def exists(self, item_id: str) -> bool:
        """Check if a record exists by ID."""
        query = f"SELECT 1 FROM {self.schema}.{self.table} WHERE id = $1"
        result = await self.db.execute_one(query, item_id)
        return result is not None