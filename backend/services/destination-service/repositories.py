"""
Destination Service Repository - Database operations for destinations, cities, and POIs
"""

from typing import List, Optional, Dict, Any
from decimal import Decimal
import asyncpg
from datetime import datetime

# Import shared utilities
import sys
sys.path.append('../../shared')
from database.manager import BaseRepository

from schemas import (
    DestinationCreate, DestinationUpdate, DestinationResponse,
    CityCreate, CityUpdate, CityResponse,
    POICreate, POIUpdate, POIResponse,
    SearchFilters, LocationSearch
)

class DestinationRepository(BaseRepository):
    """Repository for destination-related database operations"""
    
    def __init__(self, db_manager):
        super().__init__(db_manager)
        self.schema = "destinations"
    
    # Destination operations
    async def get_destinations(self, filters: SearchFilters) -> List[Dict[str, Any]]:
        """Get destinations with optional filtering"""
        query = f"""
            SELECT * FROM {self.schema}.destinations 
            WHERE 1=1
        """
        params = []
        param_count = 0
        
        if filters.search:
            param_count += 1
            query += f" AND (name ILIKE ${param_count} OR description ILIKE ${param_count} OR country ILIKE ${param_count})"
            params.append(f"%{filters.search}%")
        
        if filters.continent:
            param_count += 1
            query += f" AND continent ILIKE ${param_count}"
            params.append(f"%{filters.continent}%")
        
        if filters.country:
            param_count += 1
            query += f" AND country ILIKE ${param_count}"
            params.append(f"%{filters.country}%")
        
        if filters.category:
            param_count += 1
            query += f" AND category ILIKE ${param_count}"
            params.append(f"%{filters.category}%")
        
        query += " ORDER BY name"
        query += f" LIMIT {filters.limit} OFFSET {filters.offset}"
        
        return await self.fetch_all(query, *params)
    
    async def get_destination_by_id(self, destination_id: int) -> Optional[Dict[str, Any]]:
        """Get destination by ID"""
        query = f"SELECT * FROM {self.schema}.destinations WHERE id = $1"
        return await self.fetch_one(query, destination_id)
    
    async def create_destination(self, destination_data: DestinationCreate) -> Dict[str, Any]:
        """Create a new destination"""
        query = f"""
            INSERT INTO {self.schema}.destinations (
                name, description, country, continent, latitude, longitude,
                timezone, currency, language, category, image_url,
                best_time_to_visit, average_temperature, entry_requirements
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14)
            RETURNING *
        """
        
        return await self.fetch_one(
            query,
            destination_data.name,
            destination_data.description,
            destination_data.country,
            destination_data.continent,
            destination_data.latitude,
            destination_data.longitude,
            destination_data.timezone,
            destination_data.currency,
            destination_data.language,
            destination_data.category,
            destination_data.image_url,
            destination_data.best_time_to_visit,
            destination_data.average_temperature,
            destination_data.entry_requirements
        )
    
    async def update_destination(self, destination_id: int, destination_data: DestinationUpdate) -> Optional[Dict[str, Any]]:
        """Update a destination"""
        # Build dynamic update query
        set_clauses = []
        params = []
        param_count = 0
        
        for field, value in destination_data.dict(exclude_unset=True).items():
            param_count += 1
            set_clauses.append(f"{field} = ${param_count}")
            params.append(value)
        
        if not set_clauses:
            return await self.get_destination_by_id(destination_id)
        
        param_count += 1
        params.append(destination_id)
        
        query = f"""
            UPDATE {self.schema}.destinations 
            SET {', '.join(set_clauses)}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ${param_count}
            RETURNING *
        """
        
        return await self.fetch_one(query, *params)
    
    async def delete_destination(self, destination_id: int) -> bool:
        """Delete a destination"""
        query = f"DELETE FROM {self.schema}.destinations WHERE id = $1"
        result = await self.execute(query, destination_id)
        return result == "DELETE 1"
    
    # City operations
    async def get_cities(self, filters: SearchFilters) -> List[Dict[str, Any]]:
        """Get cities with optional filtering"""
        query = f"""
            SELECT c.*, d.name as destination_name, d.country 
            FROM {self.schema}.cities c
            JOIN {self.schema}.destinations d ON c.destination_id = d.id
            WHERE 1=1
        """
        params = []
        param_count = 0
        
        if filters.search:
            param_count += 1
            query += f" AND (c.name ILIKE ${param_count} OR c.description ILIKE ${param_count})"
            params.append(f"%{filters.search}%")
        
        if filters.country:
            param_count += 1
            query += f" AND d.country ILIKE ${param_count}"
            params.append(f"%{filters.country}%")
        
        if filters.destination_id:
            param_count += 1
            query += f" AND c.destination_id = ${param_count}"
            params.append(filters.destination_id)
        
        query += " ORDER BY c.name"
        query += f" LIMIT {filters.limit} OFFSET {filters.offset}"
        
        return await self.fetch_all(query, *params)
    
    async def get_city_by_id(self, city_id: int) -> Optional[Dict[str, Any]]:
        """Get city by ID"""
        query = f"""
            SELECT c.*, d.name as destination_name, d.country 
            FROM {self.schema}.cities c
            JOIN {self.schema}.destinations d ON c.destination_id = d.id
            WHERE c.id = $1
        """
        return await self.fetch_one(query, city_id)
    
    async def create_city(self, city_data: CityCreate) -> Dict[str, Any]:
        """Create a new city"""
        query = f"""
            INSERT INTO {self.schema}.cities (
                name, destination_id, description, latitude, longitude,
                population, area_km2, timezone, image_url, is_capital, is_popular
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
            RETURNING *
        """
        
        return await self.fetch_one(
            query,
            city_data.name,
            city_data.destination_id,
            city_data.description,
            city_data.latitude,
            city_data.longitude,
            city_data.population,
            city_data.area_km2,
            city_data.timezone,
            city_data.image_url,
            city_data.is_capital,
            city_data.is_popular
        )
    
    # POI operations
    async def get_city_pois(self, city_id: int, category: Optional[str] = None, 
                           search: Optional[str] = None, limit: int = 20, 
                           offset: int = 0) -> List[Dict[str, Any]]:
        """Get points of interest for a city"""
        query = f"SELECT * FROM {self.schema}.pois WHERE city_id = $1"
        params = [city_id]
        param_count = 1
        
        if category:
            param_count += 1
            query += f" AND category ILIKE ${param_count}"
            params.append(f"%{category}%")
        
        if search:
            param_count += 1
            query += f" AND (name ILIKE ${param_count} OR description ILIKE ${param_count})"
            params.append(f"%{search}%")
        
        query += " ORDER BY rating DESC NULLS LAST, name"
        query += f" LIMIT {limit} OFFSET {offset}"
        
        return await self.fetch_all(query, *params)
    
    async def get_poi_by_id(self, poi_id: int) -> Optional[Dict[str, Any]]:
        """Get POI by ID"""
        query = f"""
            SELECT p.*, c.name as city_name, d.name as destination_name 
            FROM {self.schema}.pois p
            JOIN {self.schema}.cities c ON p.city_id = c.id
            JOIN {self.schema}.destinations d ON c.destination_id = d.id
            WHERE p.id = $1
        """
        return await self.fetch_one(query, poi_id)
    
    async def create_poi(self, poi_data: POICreate) -> Dict[str, Any]:
        """Create a new POI"""
        query = f"""
            INSERT INTO {self.schema}.pois (
                name, city_id, description, category, latitude, longitude,
                address, phone, website, image_url, rating, price_level,
                opening_hours, admission_fee, is_popular
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15)
            RETURNING *
        """
        
        return await self.fetch_one(
            query,
            poi_data.name,
            poi_data.city_id,
            poi_data.description,
            poi_data.category,
            poi_data.latitude,
            poi_data.longitude,
            poi_data.address,
            poi_data.phone,
            poi_data.website,
            poi_data.image_url,
            poi_data.rating,
            poi_data.price_level,
            poi_data.opening_hours,
            poi_data.admission_fee,
            poi_data.is_popular
        )
    
    # Search operations
    async def search_by_location(self, location_search: LocationSearch) -> Dict[str, List[Dict[str, Any]]]:
        """Search by geographic location"""
        # Calculate distance using the Haversine formula in SQL
        distance_calc = f"""
            (6371 * acos(
                cos(radians({location_search.latitude})) * 
                cos(radians(latitude)) * 
                cos(radians(longitude) - radians({location_search.longitude})) + 
                sin(radians({location_search.latitude})) * 
                sin(radians(latitude))
            ))
        """
        
        results = {}
        
        # Search destinations
        dest_query = f"""
            SELECT *, {distance_calc} as distance
            FROM {self.schema}.destinations 
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
            AND {distance_calc} <= {location_search.radius_km}
            ORDER BY distance
            LIMIT {location_search.limit}
        """
        results['destinations'] = await self.fetch_all(dest_query)
        
        # Search cities
        city_query = f"""
            SELECT *, {distance_calc} as distance
            FROM {self.schema}.cities 
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
            AND {distance_calc} <= {location_search.radius_km}
            ORDER BY distance
            LIMIT {location_search.limit}
        """
        results['cities'] = await self.fetch_all(city_query)
        
        # Search POIs
        poi_where = ""
        if location_search.categories:
            categories_str = "', '".join(location_search.categories)
            poi_where = f" AND category IN ('{categories_str}')"
        
        poi_query = f"""
            SELECT *, {distance_calc} as distance
            FROM {self.schema}.pois 
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
            AND {distance_calc} <= {location_search.radius_km}
            {poi_where}
            ORDER BY distance
            LIMIT {location_search.limit}
        """
        results['pois'] = await self.fetch_all(poi_query)
        
        return results
    
    async def autocomplete_search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Autocomplete search across destinations, cities, and POIs"""
        results = []
        
        # Search destinations
        dest_query = f"""
            SELECT 'destination' as type, id, name, description, country, null as category
            FROM {self.schema}.destinations
            WHERE name ILIKE $1 OR country ILIKE $1
            ORDER BY 
                CASE WHEN name ILIKE $2 THEN 1 ELSE 2 END,
                name
            LIMIT {limit // 3}
        """
        dest_results = await self.fetch_all(dest_query, f"%{query}%", f"{query}%")
        results.extend(dest_results)
        
        # Search cities
        city_query = f"""
            SELECT 'city' as type, c.id, c.name, c.description, d.country, null as category
            FROM {self.schema}.cities c
            JOIN {self.schema}.destinations d ON c.destination_id = d.id
            WHERE c.name ILIKE $1
            ORDER BY 
                CASE WHEN c.name ILIKE $2 THEN 1 ELSE 2 END,
                c.name
            LIMIT {limit // 3}
        """
        city_results = await self.fetch_all(city_query, f"%{query}%", f"{query}%")
        results.extend(city_results)
        
        # Search POIs
        poi_query = f"""
            SELECT 'poi' as type, p.id, p.name, p.description, d.country, p.category
            FROM {self.schema}.pois p
            JOIN {self.schema}.cities c ON p.city_id = c.id
            JOIN {self.schema}.destinations d ON c.destination_id = d.id
            WHERE p.name ILIKE $1 OR p.category ILIKE $1
            ORDER BY 
                CASE WHEN p.name ILIKE $2 THEN 1 ELSE 2 END,
                p.rating DESC NULLS LAST,
                p.name
            LIMIT {limit // 3}
        """
        poi_results = await self.fetch_all(poi_query, f"%{query}%", f"{query}%")
        results.extend(poi_results)
        
        return results[:limit]