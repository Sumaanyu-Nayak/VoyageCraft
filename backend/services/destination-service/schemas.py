"""
Destination Service Schemas - Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from decimal import Decimal
from datetime import datetime

# Base schemas for database models
class DestinationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    country: str = Field(..., min_length=1, max_length=100)
    continent: str = Field(..., min_length=1, max_length=50)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    timezone: Optional[str] = Field(None, max_length=50)
    currency: Optional[str] = Field(None, max_length=3)
    language: Optional[str] = Field(None, max_length=50)
    category: Optional[str] = Field(None, max_length=50)
    image_url: Optional[str] = Field(None, max_length=500)
    best_time_to_visit: Optional[str] = Field(None, max_length=500)
    average_temperature: Optional[str] = Field(None, max_length=100)
    entry_requirements: Optional[str] = Field(None, max_length=1000)

class DestinationCreate(DestinationBase):
    """Schema for creating a new destination"""
    pass

class DestinationUpdate(BaseModel):
    """Schema for updating a destination"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    continent: Optional[str] = Field(None, min_length=1, max_length=50)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    timezone: Optional[str] = Field(None, max_length=50)
    currency: Optional[str] = Field(None, max_length=3)
    language: Optional[str] = Field(None, max_length=50)
    category: Optional[str] = Field(None, max_length=50)
    image_url: Optional[str] = Field(None, max_length=500)
    best_time_to_visit: Optional[str] = Field(None, max_length=500)
    average_temperature: Optional[str] = Field(None, max_length=100)
    entry_requirements: Optional[str] = Field(None, max_length=1000)

class DestinationResponse(DestinationBase):
    """Schema for destination response"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# City schemas
class CityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    destination_id: int = Field(..., gt=0)
    description: Optional[str] = Field(None, max_length=2000)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    population: Optional[int] = Field(None, ge=0)
    area_km2: Optional[Decimal] = Field(None, ge=0)
    timezone: Optional[str] = Field(None, max_length=50)
    image_url: Optional[str] = Field(None, max_length=500)
    is_capital: bool = Field(default=False)
    is_popular: bool = Field(default=False)

class CityCreate(CityBase):
    """Schema for creating a new city"""
    pass

class CityUpdate(BaseModel):
    """Schema for updating a city"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    population: Optional[int] = Field(None, ge=0)
    area_km2: Optional[Decimal] = Field(None, ge=0)
    timezone: Optional[str] = Field(None, max_length=50)
    image_url: Optional[str] = Field(None, max_length=500)
    is_capital: Optional[bool] = None
    is_popular: Optional[bool] = None

class CityResponse(CityBase):
    """Schema for city response"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Point of Interest (POI) schemas
class POIBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    city_id: int = Field(..., gt=0)
    description: Optional[str] = Field(None, max_length=2000)
    category: str = Field(..., min_length=1, max_length=50)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    address: Optional[str] = Field(None, max_length=500)
    phone: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=500)
    image_url: Optional[str] = Field(None, max_length=500)
    rating: Optional[Decimal] = Field(None, ge=0, le=5)
    price_level: Optional[int] = Field(None, ge=1, le=4)
    opening_hours: Optional[Dict[str, str]] = None
    admission_fee: Optional[str] = Field(None, max_length=100)
    is_popular: bool = Field(default=False)

class POICreate(POIBase):
    """Schema for creating a new POI"""
    pass

class POIUpdate(BaseModel):
    """Schema for updating a POI"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    address: Optional[str] = Field(None, max_length=500)
    phone: Optional[str] = Field(None, max_length=20)
    website: Optional[str] = Field(None, max_length=500)
    image_url: Optional[str] = Field(None, max_length=500)
    rating: Optional[Decimal] = Field(None, ge=0, le=5)
    price_level: Optional[int] = Field(None, ge=1, le=4)
    opening_hours: Optional[Dict[str, str]] = None
    admission_fee: Optional[str] = Field(None, max_length=100)
    is_popular: Optional[bool] = None

class POIResponse(POIBase):
    """Schema for POI response"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Search and filter schemas
class SearchFilters(BaseModel):
    """Schema for search filters"""
    search: Optional[str] = Field(None, max_length=200)
    continent: Optional[str] = Field(None, max_length=50)
    country: Optional[str] = Field(None, max_length=100)
    category: Optional[str] = Field(None, max_length=50)
    destination_id: Optional[int] = Field(None, gt=0)
    city_id: Optional[int] = Field(None, gt=0)
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    
class LocationSearch(BaseModel):
    """Schema for location-based search"""
    latitude: Decimal = Field(..., ge=-90, le=90)
    longitude: Decimal = Field(..., ge=-180, le=180)
    radius_km: Decimal = Field(default=50, ge=1, le=1000)
    categories: Optional[List[str]] = Field(default=None)
    limit: int = Field(default=20, ge=1, le=100)

# External API response schemas
class WeatherResponse(BaseModel):
    """Schema for weather data response"""
    location: str
    temperature: float
    condition: str
    humidity: int
    wind_speed: float
    description: str
    icon: Optional[str] = None
    feels_like: Optional[float] = None
    uv_index: Optional[int] = None

class AttractionResponse(BaseModel):
    """Schema for external attraction data"""
    name: str
    description: Optional[str] = None
    rating: Optional[float] = None
    price_level: Optional[int] = None
    address: Optional[str] = None
    website: Optional[str] = None
    photo_url: Optional[str] = None
    categories: Optional[List[str]] = None
    opening_hours: Optional[Dict[str, str]] = None

class PhotoResponse(BaseModel):
    """Schema for photo data"""
    url: str
    caption: Optional[str] = None
    photographer: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    source: Optional[str] = None

# Autocomplete response schema
class AutocompleteResult(BaseModel):
    """Schema for autocomplete search results"""
    type: str = Field(..., description="Type: destination, city, or poi")
    id: int
    name: str
    description: Optional[str] = None
    country: Optional[str] = None
    category: Optional[str] = None

class AutocompleteResponse(BaseModel):
    """Schema for autocomplete response"""
    results: List[AutocompleteResult]
    total: int

# Combined search results
class LocationSearchResult(BaseModel):
    """Schema for location-based search results"""
    destinations: List[DestinationResponse]
    cities: List[CityResponse]
    pois: List[POIResponse]
    total_results: int
    search_center: Dict[str, Decimal]
    radius_km: Decimal