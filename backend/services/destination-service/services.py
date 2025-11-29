"""
Destination Service Business Logic - Service layer for destinations, cities, and POIs
"""

from typing import List, Optional, Dict, Any
import httpx
import os
from decimal import Decimal
import asyncio
import json
from datetime import datetime

from repositories import DestinationRepository
from schemas import (
    DestinationCreate, DestinationUpdate, DestinationResponse,
    CityCreate, CityUpdate, CityResponse,
    POICreate, POIUpdate, POIResponse,
    SearchFilters, LocationSearch, LocationSearchResult,
    WeatherResponse, AttractionResponse, PhotoResponse,
    AutocompleteResult, AutocompleteResponse
)

class DestinationService:
    """Service layer for destination-related business logic"""
    
    def __init__(self, destination_repository: DestinationRepository):
        self.repository = destination_repository
        self.weather_api_key = os.getenv("OPENWEATHER_API_KEY")
        self.google_api_key = os.getenv("GOOGLE_MAPS_API_KEY")
        self.unsplash_api_key = os.getenv("UNSPLASH_API_KEY")
    
    # Destination services
    async def get_destinations(self, filters: SearchFilters) -> List[DestinationResponse]:
        """Get destinations with filtering"""
        destinations_data = await self.repository.get_destinations(filters)
        return [DestinationResponse(**dest) for dest in destinations_data]
    
    async def get_destination_by_id(self, destination_id: int) -> Optional[DestinationResponse]:
        """Get destination by ID"""
        destination_data = await self.repository.get_destination_by_id(destination_id)
        if destination_data:
            return DestinationResponse(**destination_data)
        return None
    
    async def create_destination(self, destination_data: DestinationCreate) -> DestinationResponse:
        """Create a new destination"""
        # Validate destination doesn't already exist
        existing_destinations = await self.repository.get_destinations(
            SearchFilters(search=destination_data.name, country=destination_data.country, limit=1)
        )
        
        if existing_destinations:
            raise ValueError(f"Destination '{destination_data.name}' already exists in {destination_data.country}")
        
        # If coordinates not provided, try to geocode
        if not destination_data.latitude or not destination_data.longitude:
            coords = await self._geocode_location(f"{destination_data.name}, {destination_data.country}")
            if coords:
                destination_data.latitude = coords['latitude']
                destination_data.longitude = coords['longitude']
        
        # Create destination
        created_destination = await self.repository.create_destination(destination_data)
        return DestinationResponse(**created_destination)
    
    async def update_destination(self, destination_id: int, destination_data: DestinationUpdate) -> Optional[DestinationResponse]:
        """Update a destination"""
        updated_destination = await self.repository.update_destination(destination_id, destination_data)
        if updated_destination:
            return DestinationResponse(**updated_destination)
        return None
    
    async def delete_destination(self, destination_id: int) -> bool:
        """Delete a destination"""
        return await self.repository.delete_destination(destination_id)
    
    # City services
    async def get_cities(self, filters: SearchFilters) -> List[CityResponse]:
        """Get cities with filtering"""
        cities_data = await self.repository.get_cities(filters)
        return [CityResponse(**city) for city in cities_data]
    
    async def get_city_by_id(self, city_id: int) -> Optional[CityResponse]:
        """Get city by ID"""
        city_data = await self.repository.get_city_by_id(city_id)
        if city_data:
            return CityResponse(**city_data)
        return None
    
    async def create_city(self, city_data: CityCreate) -> CityResponse:
        """Create a new city"""
        # Validate city doesn't already exist in the destination
        existing_cities = await self.repository.get_cities(
            SearchFilters(search=city_data.name, destination_id=city_data.destination_id, limit=1)
        )
        
        if existing_cities:
            raise ValueError(f"City '{city_data.name}' already exists in this destination")
        
        # If coordinates not provided, try to geocode
        if not city_data.latitude or not city_data.longitude:
            destination = await self.repository.get_destination_by_id(city_data.destination_id)
            if destination:
                coords = await self._geocode_location(f"{city_data.name}, {destination['country']}")
                if coords:
                    city_data.latitude = coords['latitude']
                    city_data.longitude = coords['longitude']
        
        # Create city
        created_city = await self.repository.create_city(city_data)
        return CityResponse(**created_city)
    
    # POI services
    async def get_city_pois(self, city_id: int, category: Optional[str] = None,
                           search: Optional[str] = None, limit: int = 20,
                           offset: int = 0) -> List[POIResponse]:
        """Get points of interest for a city"""
        pois_data = await self.repository.get_city_pois(city_id, category, search, limit, offset)
        return [POIResponse(**poi) for poi in pois_data]
    
    async def get_poi_by_id(self, poi_id: int) -> Optional[POIResponse]:
        """Get POI by ID"""
        poi_data = await self.repository.get_poi_by_id(poi_id)
        if poi_data:
            return POIResponse(**poi_data)
        return None
    
    async def create_poi(self, poi_data: POICreate) -> POIResponse:
        """Create a new POI"""
        # If coordinates not provided, try to geocode using address or city
        if not poi_data.latitude or not poi_data.longitude:
            city = await self.repository.get_city_by_id(poi_data.city_id)
            if city:
                address = poi_data.address or poi_data.name
                coords = await self._geocode_location(f"{address}, {city['name']}, {city['country']}")
                if coords:
                    poi_data.latitude = coords['latitude']
                    poi_data.longitude = coords['longitude']
        
        # Create POI
        created_poi = await self.repository.create_poi(poi_data)
        return POIResponse(**created_poi)
    
    # Search services
    async def search_by_location(self, location_search: LocationSearch) -> LocationSearchResult:
        """Search by geographic location"""
        results = await self.repository.search_by_location(location_search)
        
        # Convert to response models
        destinations = [DestinationResponse(**dest) for dest in results.get('destinations', [])]
        cities = [CityResponse(**city) for city in results.get('cities', [])]
        pois = [POIResponse(**poi) for poi in results.get('pois', [])]
        
        total_results = len(destinations) + len(cities) + len(pois)
        
        return LocationSearchResult(
            destinations=destinations,
            cities=cities,
            pois=pois,
            total_results=total_results,
            search_center={'latitude': location_search.latitude, 'longitude': location_search.longitude},
            radius_km=location_search.radius_km
        )
    
    async def autocomplete_search(self, query: str, limit: int = 10) -> AutocompleteResponse:
        """Autocomplete search"""
        results_data = await self.repository.autocomplete_search(query, limit)
        
        results = [
            AutocompleteResult(
                type=result['type'],
                id=result['id'],
                name=result['name'],
                description=result.get('description'),
                country=result.get('country'),
                category=result.get('category')
            )
            for result in results_data
        ]
        
        return AutocompleteResponse(results=results, total=len(results))
    
    # External API integration services
    async def get_destination_weather(self, destination_id: int) -> Optional[WeatherResponse]:
        """Get current weather for a destination"""
        if not self.weather_api_key:
            return None
        
        destination = await self.repository.get_destination_by_id(destination_id)
        if not destination or not destination.get('latitude') or not destination.get('longitude'):
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                url = "https://api.openweathermap.org/data/2.5/weather"
                params = {
                    'lat': float(destination['latitude']),
                    'lon': float(destination['longitude']),
                    'appid': self.weather_api_key,
                    'units': 'metric'
                }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                return WeatherResponse(
                    location=destination['name'],
                    temperature=data['main']['temp'],
                    condition=data['weather'][0]['main'],
                    humidity=data['main']['humidity'],
                    wind_speed=data['wind']['speed'],
                    description=data['weather'][0]['description'],
                    icon=data['weather'][0].get('icon'),
                    feels_like=data['main'].get('feels_like'),
                    uv_index=None  # Would need separate UV API call
                )
        
        except Exception as e:
            print(f"Error fetching weather data: {e}")
            return None
    
    async def get_external_attractions(self, city_id: int) -> List[AttractionResponse]:
        """Get popular attractions from external APIs"""
        if not self.google_api_key:
            return []
        
        city = await self.repository.get_city_by_id(city_id)
        if not city or not city.get('latitude') or not city.get('longitude'):
            return []
        
        try:
            async with httpx.AsyncClient() as client:
                # Use Google Places API to find tourist attractions
                url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
                params = {
                    'location': f"{city['latitude']},{city['longitude']}",
                    'radius': 50000,  # 50km radius
                    'type': 'tourist_attraction',
                    'key': self.google_api_key
                }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                attractions = []
                
                for place in data.get('results', [])[:10]:  # Limit to 10 results
                    attraction = AttractionResponse(
                        name=place['name'],
                        rating=place.get('rating'),
                        price_level=place.get('price_level'),
                        address=place.get('vicinity'),
                        photo_url=self._get_google_photo_url(place.get('photos', [{}])[0].get('photo_reference')) if place.get('photos') else None,
                        categories=place.get('types', [])
                    )
                    attractions.append(attraction)
                
                return attractions
        
        except Exception as e:
            print(f"Error fetching external attractions: {e}")
            return []
    
    async def get_destination_photos(self, destination_id: int, limit: int = 10) -> List[PhotoResponse]:
        """Get photos for a destination from external APIs"""
        if not self.unsplash_api_key:
            return []
        
        destination = await self.repository.get_destination_by_id(destination_id)
        if not destination:
            return []
        
        try:
            async with httpx.AsyncClient() as client:
                url = "https://api.unsplash.com/search/photos"
                headers = {'Authorization': f'Client-ID {self.unsplash_api_key}'}
                params = {
                    'query': f"{destination['name']} {destination['country']} travel",
                    'per_page': limit,
                    'orientation': 'landscape'
                }
                
                response = await client.get(url, headers=headers, params=params)
                response.raise_for_status()
                
                data = response.json()
                photos = []
                
                for photo in data.get('results', []):
                    photo_response = PhotoResponse(
                        url=photo['urls']['regular'],
                        caption=photo.get('alt_description') or photo.get('description'),
                        photographer=photo['user']['name'],
                        width=photo['width'],
                        height=photo['height'],
                        source='Unsplash'
                    )
                    photos.append(photo_response)
                
                return photos
        
        except Exception as e:
            print(f"Error fetching destination photos: {e}")
            return []
    
    # Helper methods
    async def _geocode_location(self, address: str) -> Optional[Dict[str, float]]:
        """Geocode an address to get coordinates"""
        if not self.google_api_key:
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                url = "https://maps.googleapis.com/maps/api/geocode/json"
                params = {
                    'address': address,
                    'key': self.google_api_key
                }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                if data['results']:
                    location = data['results'][0]['geometry']['location']
                    return {
                        'latitude': location['lat'],
                        'longitude': location['lng']
                    }
        
        except Exception as e:
            print(f"Error geocoding location: {e}")
        
        return None
    
    def _get_google_photo_url(self, photo_reference: str) -> Optional[str]:
        """Get Google Places photo URL"""
        if not photo_reference or not self.google_api_key:
            return None
        
        return f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=400&photoreference={photo_reference}&key={self.google_api_key}"