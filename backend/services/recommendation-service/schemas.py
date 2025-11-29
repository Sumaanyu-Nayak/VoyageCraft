"""
AI Recommendation Service Schemas - Pydantic models for ML-powered recommendations
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any, Union
from decimal import Decimal
from datetime import datetime, date as Date
from enum import Enum

# Enums for recommendation types
class RecommendationType(str, Enum):
    DESTINATION = "destination"
    ACTIVITY = "activity"
    ACCOMMODATION = "accommodation"
    RESTAURANT = "restaurant"
    EXPERIENCE = "experience"

class TravelStyle(str, Enum):
    ADVENTURE = "adventure"
    RELAXATION = "relaxation"
    CULTURAL = "cultural"
    LUXURY = "luxury"
    BUDGET = "budget"
    FAMILY = "family"
    SOLO = "solo"
    ROMANTIC = "romantic"
    BUSINESS = "business"

class SeasonPreference(str, Enum):
    SPRING = "spring"
    SUMMER = "summer"
    AUTUMN = "autumn"
    WINTER = "winter"
    ANY = "any"

# Base recommendation schemas
class RecommendationRequest(BaseModel):
    """Request schema for generating recommendations"""
    destination_preferences: Optional[List[str]] = Field(default=None, description="Preferred destination types")
    budget_range: Optional[tuple[float, float]] = Field(default=None, description="Budget range (min, max)")
    travel_dates: Optional[tuple[Date, Date]] = Field(default=None, description="Travel dates (start, end)")
    travel_style: Optional[List[TravelStyle]] = Field(default=None, description="Travel style preferences")
    group_size: Optional[int] = Field(default=1, ge=1, le=20, description="Number of travelers")
    duration_days: Optional[int] = Field(default=None, ge=1, le=365, description="Trip duration in days")
    interests: Optional[List[str]] = Field(default=None, description="User interests and hobbies")
    accessibility_needs: Optional[List[str]] = Field(default=None, description="Accessibility requirements")
    dietary_restrictions: Optional[List[str]] = Field(default=None, description="Dietary restrictions")
    language_preferences: Optional[List[str]] = Field(default=None, description="Preferred languages")
    exclude_destinations: Optional[List[str]] = Field(default=None, description="Destinations to exclude")
    include_similar_to: Optional[List[str]] = Field(default=None, description="Find destinations similar to these")

class RecommendationResponse(BaseModel):
    """Response schema for recommendations"""
    id: str = Field(..., description="Unique recommendation ID")
    type: RecommendationType = Field(..., description="Type of recommendation")
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed description")
    destination_id: Optional[int] = Field(default=None, description="Related destination ID")
    city_id: Optional[int] = Field(default=None, description="Related city ID")
    poi_id: Optional[int] = Field(default=None, description="Related POI ID")
    confidence_score: float = Field(..., ge=0, le=1, description="ML confidence score")
    relevance_score: float = Field(..., ge=0, le=1, description="Relevance to user preferences")
    estimated_cost: Optional[Decimal] = Field(default=None, description="Estimated cost")
    estimated_duration: Optional[int] = Field(default=None, description="Estimated duration in minutes")
    best_time_to_visit: Optional[str] = Field(default=None, description="Best time to visit")
    tags: List[str] = Field(default=[], description="Relevant tags")
    images: List[str] = Field(default=[], description="Image URLs")
    reasons: List[str] = Field(default=[], description="Why this was recommended")
    similar_recommendations: Optional[List[str]] = Field(default=None, description="Similar recommendation IDs")
    booking_info: Optional[Dict[str, Any]] = Field(default=None, description="Booking information")
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Itinerary generation schemas
class ItineraryGenerationRequest(BaseModel):
    """Request schema for generating complete itineraries"""
    destination: str = Field(..., description="Primary destination")
    start_date: Date = Field(..., description="Trip start date")
    end_date: Date = Field(..., description="Trip end date")
    budget: Optional[Decimal] = Field(default=None, ge=0, description="Total budget")
    currency: str = Field(default="USD", max_length=3, description="Currency code")
    travelers: int = Field(default=1, ge=1, le=20, description="Number of travelers")
    travel_style: List[TravelStyle] = Field(..., description="Travel style preferences")
    interests: List[str] = Field(..., description="Interests and preferences")
    accommodation_type: Optional[str] = Field(default=None, description="Preferred accommodation type")
    transportation_preferences: Optional[List[str]] = Field(default=None, description="Transportation preferences")
    meal_preferences: Optional[List[str]] = Field(default=None, description="Meal preferences")
    activity_level: Optional[str] = Field(default="moderate", pattern="^(low|moderate|high)$")
    cultural_interests: Optional[List[str]] = Field(default=None, description="Cultural interests")
    outdoor_activities: Optional[List[str]] = Field(default=None, description="Outdoor activity preferences")
    
    @field_validator('end_date')
    @classmethod
    def validate_end_date(cls, v, info):
        if 'start_date' in info.data and v <= info.data['start_date']:
            raise ValueError('end_date must be after start_date')
        return v

class ItineraryDay(BaseModel):
    """Single day in an itinerary"""
    day_number: int = Field(..., ge=1, description="Day number in the itinerary")
    date: Date = Field(..., description="Date for this day")
    theme: Optional[str] = Field(default=None, description="Theme for the day")
    activities: List[Dict[str, Any]] = Field(..., description="Scheduled activities")
    accommodation: Optional[Dict[str, Any]] = Field(default=None, description="Accommodation details")
    meals: List[Dict[str, Any]] = Field(default=[], description="Meal recommendations")
    transportation: List[Dict[str, Any]] = Field(default=[], description="Transportation details")
    estimated_cost: Decimal = Field(default=0, ge=0, description="Estimated cost for the day")
    total_duration: int = Field(default=0, description="Total activity duration in minutes")
    free_time: int = Field(default=0, description="Free time in minutes")
    notes: Optional[str] = Field(default=None, description="Special notes for the day")

class ItineraryResponse(BaseModel):
    """Response schema for generated itineraries"""
    id: str = Field(..., description="Unique itinerary ID")
    title: str = Field(..., description="Itinerary title")
    description: str = Field(..., description="Itinerary description")
    destination: str = Field(..., description="Primary destination")
    total_days: int = Field(..., ge=1, description="Total number of days")
    total_cost: Decimal = Field(..., ge=0, description="Total estimated cost")
    currency: str = Field(..., description="Currency code")
    days: List[ItineraryDay] = Field(..., description="Daily itinerary")
    highlights: List[str] = Field(default=[], description="Trip highlights")
    recommendations: List[str] = Field(default=[], description="Additional recommendations")
    optimization_suggestions: List[str] = Field(default=[], description="Optimization suggestions")
    confidence_score: float = Field(..., ge=0, le=1, description="Overall confidence score")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)

# User preferences schemas
class UserPreferencesUpdate(BaseModel):
    """Schema for updating user travel preferences"""
    travel_styles: Optional[List[TravelStyle]] = Field(default=None)
    budget_range: Optional[tuple[float, float]] = Field(default=None)
    preferred_seasons: Optional[List[SeasonPreference]] = Field(default=None)
    interests: Optional[List[str]] = Field(default=None)
    cuisines: Optional[List[str]] = Field(default=None)
    accommodation_types: Optional[List[str]] = Field(default=None)
    transportation_preferences: Optional[List[str]] = Field(default=None)
    activity_preferences: Optional[List[str]] = Field(default=None)
    cultural_interests: Optional[List[str]] = Field(default=None)
    languages: Optional[List[str]] = Field(default=None)
    accessibility_needs: Optional[List[str]] = Field(default=None)
    dietary_restrictions: Optional[List[str]] = Field(default=None)
    avoid_destinations: Optional[List[str]] = Field(default=None)
    favorite_destinations: Optional[List[str]] = Field(default=None)

class PersonalizedSuggestionsRequest(BaseModel):
    """Request schema for personalized suggestions"""
    suggestion_type: Optional[RecommendationType] = Field(default=None)
    limit: int = Field(default=20, ge=1, le=100)
    include_visited: bool = Field(default=False)
    time_frame: Optional[str] = Field(default=None, pattern="^(weekend|week|month|season|year)$")
    budget_conscious: bool = Field(default=False)
    trending_only: bool = Field(default=False)

# Analytics and insights schemas
class UserInsights(BaseModel):
    """User travel insights and patterns"""
    travel_frequency: str = Field(..., description="Travel frequency pattern")
    preferred_seasons: List[str] = Field(..., description="Preferred travel seasons")
    average_trip_duration: float = Field(..., description="Average trip duration in days")
    budget_patterns: Dict[str, Any] = Field(..., description="Budget spending patterns")
    destination_preferences: List[str] = Field(..., description="Top destination preferences")
    activity_preferences: List[str] = Field(..., description="Top activity preferences")
    travel_style_profile: Dict[str, float] = Field(..., description="Travel style preference scores")
    recommendation_accuracy: float = Field(..., description="Historical recommendation accuracy")
    exploration_tendency: str = Field(..., description="Tendency to explore new vs familiar")

# Trending and social schemas
class TrendingDestination(BaseModel):
    """Trending destination information"""
    destination_id: int = Field(..., description="Destination ID")
    name: str = Field(..., description="Destination name")
    country: str = Field(..., description="Country")
    trend_score: float = Field(..., ge=0, description="Trending score")
    growth_rate: float = Field(..., description="Growth rate percentage")
    visitor_count: int = Field(..., ge=0, description="Recent visitor count")
    average_rating: float = Field(..., ge=0, le=5, description="Average user rating")
    reasons: List[str] = Field(..., description="Reasons for trending")
    images: List[str] = Field(default=[], description="Image URLs")

class TrendingDestinationsResponse(BaseModel):
    """Response for trending destinations"""
    destinations: List[TrendingDestination] = Field(..., description="Trending destinations")
    time_period: str = Field(..., description="Analysis time period")
    total_count: int = Field(..., description="Total trending destinations")
    last_updated: datetime = Field(..., description="Last update timestamp")

class SimilarUser(BaseModel):
    """Similar user information"""
    user_id: str = Field(..., description="Anonymous user ID")
    similarity_score: float = Field(..., ge=0, le=1, description="Similarity score")
    common_interests: List[str] = Field(..., description="Common interests")
    common_destinations: List[str] = Field(..., description="Common visited destinations")
    travel_style_overlap: float = Field(..., ge=0, le=1, description="Travel style similarity")

class SimilarUsersResponse(BaseModel):
    """Response for similar users"""
    similar_users: List[SimilarUser] = Field(..., description="Similar users")
    total_count: int = Field(..., description="Total similar users found")
    analysis_basis: List[str] = Field(..., description="Basis for similarity analysis")

# ML model schemas
class ModelPerformanceMetrics(BaseModel):
    """ML model performance metrics"""
    model_type: str = Field(..., description="Type of ML model")
    accuracy: float = Field(..., ge=0, le=1, description="Model accuracy")
    precision: float = Field(..., ge=0, le=1, description="Model precision")
    recall: float = Field(..., ge=0, le=1, description="Model recall")
    f1_score: float = Field(..., ge=0, le=1, description="F1 score")
    training_date: datetime = Field(..., description="Last training date")
    data_points: int = Field(..., ge=0, description="Number of training data points")
    feature_count: int = Field(..., ge=0, description="Number of features")

class ModelStatus(BaseModel):
    """Overall ML model status"""
    models: List[ModelPerformanceMetrics] = Field(..., description="Individual model metrics")
    overall_health: str = Field(..., description="Overall system health")
    recommendation_count_24h: int = Field(..., description="Recommendations generated in last 24h")
    average_response_time: float = Field(..., description="Average response time in ms")
    last_retrain: datetime = Field(..., description="Last retraining timestamp")

# Feedback and interaction schemas
class UserFeedback(BaseModel):
    """User feedback on recommendations"""
    recommendation_id: str = Field(..., description="Recommendation ID")
    feedback_type: str = Field(..., pattern="^(like|dislike|save|book|view)$")
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=500)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class UserInteraction(BaseModel):
    """User interaction tracking"""
    user_id: str = Field(..., description="User ID")
    interaction_type: str = Field(..., description="Type of interaction")
    content_id: Optional[str] = Field(default=None, description="Content ID")
    metadata: Dict[str, Any] = Field(default={}, description="Additional metadata")
    timestamp: datetime = Field(default_factory=datetime.utcnow)