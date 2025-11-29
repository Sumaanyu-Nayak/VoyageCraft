"""
Shared models and schemas for VoyageCraft microservices.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, Field, validator
from enum import Enum
import uuid


# Base Models
class BaseSchema(BaseModel):
    """Base schema with common fields."""
    id: Optional[uuid.UUID] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat(),
            uuid.UUID: lambda v: str(v)
        }


# Enums
class TripStatus(str, Enum):
    PLANNING = "planning"
    BOOKED = "booked"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class NotificationType(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


class NotificationStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class InteractionType(str, Enum):
    VIEW = "view"
    LIKE = "like"
    SAVE = "save"
    BOOK = "book"
    SHARE = "share"


class POICategory(str, Enum):
    ATTRACTION = "attraction"
    RESTAURANT = "restaurant"
    HOTEL = "hotel"
    ACTIVITY = "activity"
    TRANSPORT = "transport"
    SHOPPING = "shopping"
    NIGHTLIFE = "nightlife"


# User Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: Optional[date] = None
    phone: Optional[str] = None
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    date_of_birth: Optional[date] = None
    phone: Optional[str] = None
    profile_image_url: Optional[str] = None


class UserResponse(BaseSchema):
    email: EmailStr
    first_name: str
    last_name: str
    date_of_birth: Optional[date] = None
    phone: Optional[str] = None
    profile_image_url: Optional[str] = None
    is_verified: bool = False
    is_active: bool = True


class UserPreferences(BaseSchema):
    user_id: uuid.UUID
    travel_style: Optional[Dict[str, Any]] = None
    budget_range: Optional[Dict[str, Any]] = None
    preferred_activities: Optional[List[str]] = None
    dietary_restrictions: Optional[List[str]] = None
    accessibility_needs: Optional[List[str]] = None
    language_preferences: Optional[List[str]] = None


# Authentication Models
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None


# Destination Models
class CountryResponse(BaseSchema):
    name: str
    code: str
    continent: str
    currency: Optional[str] = None
    language: Optional[str] = None


class CityCreate(BaseModel):
    country_id: uuid.UUID
    name: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    timezone: Optional[str] = None
    population: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    average_cost_per_day: Optional[float] = None
    best_time_to_visit: Optional[Dict[str, Any]] = None


class CityResponse(BaseSchema):
    country_id: uuid.UUID
    name: str
    latitude: float
    longitude: float
    timezone: Optional[str] = None
    population: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    average_cost_per_day: Optional[float] = None
    best_time_to_visit: Optional[Dict[str, Any]] = None
    country: Optional[CountryResponse] = None


class POICreate(BaseModel):
    city_id: uuid.UUID
    name: str
    category: POICategory
    subcategory: Optional[str] = None
    description: Optional[str] = None
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    price_range: Optional[str] = None
    opening_hours: Optional[Dict[str, Any]] = None
    images: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class POIResponse(BaseSchema):
    city_id: uuid.UUID
    name: str
    category: POICategory
    subcategory: Optional[str] = None
    description: Optional[str] = None
    latitude: float
    longitude: float
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = None
    price_range: Optional[str] = None
    opening_hours: Optional[Dict[str, Any]] = None
    images: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    city: Optional[CityResponse] = None


# Trip and Booking Models
class TripCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: date
    end_date: date
    budget: Optional[float] = Field(None, gt=0)
    
    @validator('end_date')
    def validate_dates(cls, v, values):
        if 'start_date' in values and v <= values['start_date']:
            raise ValueError('End date must be after start date')
        return v


class TripUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    budget: Optional[float] = Field(None, gt=0)
    status: Optional[TripStatus] = None


class TripResponse(BaseSchema):
    user_id: uuid.UUID
    title: str
    description: Optional[str] = None
    start_date: date
    end_date: date
    status: TripStatus
    budget: Optional[float] = None
    total_cost: Optional[float] = None


class ItineraryItemCreate(BaseModel):
    trip_id: uuid.UUID
    poi_id: Optional[uuid.UUID] = None
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    scheduled_date: date
    start_time: Optional[str] = None  # Time format: HH:MM
    end_time: Optional[str] = None
    cost: Optional[float] = Field(None, ge=0)


class ItineraryItemResponse(BaseSchema):
    trip_id: uuid.UUID
    poi_id: Optional[uuid.UUID] = None
    title: str
    description: Optional[str] = None
    scheduled_date: date
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    cost: Optional[float] = None
    booking_reference: Optional[str] = None
    booking_status: BookingStatus
    poi: Optional[POIResponse] = None


# Recommendation Models
class RecommendationRequest(BaseModel):
    user_id: Optional[uuid.UUID] = None
    destination: Optional[str] = None
    budget: Optional[float] = None
    duration_days: Optional[int] = None
    travel_style: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    query: Optional[str] = None  # Natural language query


class RecommendationResponse(BaseModel):
    destinations: List[CityResponse] = []
    pois: List[POIResponse] = []
    activities: List[Dict[str, Any]] = []
    estimated_cost: Optional[float] = None
    confidence_score: Optional[float] = None
    explanation: Optional[str] = None


class UserInteraction(BaseSchema):
    user_id: uuid.UUID
    interaction_type: InteractionType
    item_type: str
    item_id: uuid.UUID
    metadata: Optional[Dict[str, Any]] = None


# Notification Models
class NotificationCreate(BaseModel):
    user_id: uuid.UUID
    type: NotificationType
    title: Optional[str] = None
    message: str
    scheduled_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


class NotificationResponse(BaseSchema):
    user_id: uuid.UUID
    type: NotificationType
    title: Optional[str] = None
    message: str
    status: NotificationStatus
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None


# Search and Filter Models
class SearchFilters(BaseModel):
    query: Optional[str] = None
    category: Optional[POICategory] = None
    min_rating: Optional[float] = Field(None, ge=0, le=5)
    max_price: Optional[float] = Field(None, gt=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    radius_km: Optional[float] = Field(None, gt=0)
    tags: Optional[List[str]] = None


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int
    
    @classmethod
    def create(cls, items: List[Any], total: int, page: int, size: int):
        pages = (total + size - 1) // size  # Ceiling division
        return cls(
            items=items,
            total=total,
            page=page,
            size=size,
            pages=pages
        )


# API Response Models
class APIResponse(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None
    errors: Optional[List[str]] = None


class HealthCheck(BaseModel):
    service: str
    status: str
    timestamp: datetime
    version: Optional[str] = None
    database: Optional[str] = None


# External API Models
class WeatherInfo(BaseModel):
    temperature: float
    description: str
    humidity: Optional[int] = None
    wind_speed: Optional[float] = None


class CurrencyRate(BaseModel):
    from_currency: str
    to_currency: str
    rate: float
    last_updated: datetime


class FlightSearchResult(BaseModel):
    airline: str
    flight_number: str
    departure_airport: str
    arrival_airport: str
    departure_time: datetime
    arrival_time: datetime
    price: float
    currency: str
    duration_minutes: int
    stops: int = 0


class HotelSearchResult(BaseModel):
    name: str
    address: str
    rating: Optional[float] = None
    price_per_night: float
    currency: str
    amenities: List[str] = []
    images: List[str] = []
    availability: bool = True