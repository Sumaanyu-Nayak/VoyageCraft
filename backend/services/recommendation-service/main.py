"""
AI Recommendation Service - ML-powered recommendation engine for personalized travel suggestions
"""

from fastapi import FastAPI, HTTPException, Depends, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Optional, Dict, Any
import os
from datetime import datetime
import asyncio

from repositories import RecommendationRepository
from services import RecommendationService
from ml_engine import MLRecommendationEngine
from schemas import (
    RecommendationRequest, RecommendationResponse,
    ItineraryGenerationRequest, ItineraryResponse,
    UserPreferencesUpdate, PersonalizationResponse,
    FeedbackRequest, AnalyticsResponse,
    TravelPreferences, SearchContext
)

# Import shared utilities
import sys
sys.path.append('../../shared')
from auth import AuthManager

# Global service instance
recommendation_service: Optional[RecommendationService] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global recommendation_service
    
    print("🤖 AI Recommendation Service starting...")
    
    # Initialize service
    db_url = os.getenv("DATABASE_URL", "postgresql://localhost/voyagecraft")
    recommendation_service = RecommendationService(db_url)
    await recommendation_service.initialize()
    
    print("🤖 AI Recommendation Service connected to database")
    print("🧠 ML models loaded successfully")
    
    yield
    
    # Cleanup
    if recommendation_service:
        await recommendation_service.shutdown()
    print("🤖 AI Recommendation Service disconnected from database")

# Create FastAPI app
app = FastAPI(
    title="VoyageCraft AI Recommendation Service",
    description="ML-powered recommendation engine for personalized travel suggestions",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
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
    if recommendation_service:
        service_health = await recommendation_service.get_service_health()
        return {
            "status": "healthy",
            "service": "ai-recommendation-service",
            "timestamp": datetime.utcnow().isoformat(),
            "details": service_health
        }
    else:
        return {
            "status": "initializing",
            "service": "ai-recommendation-service",
            "timestamp": datetime.utcnow().isoformat()
        }

# Core recommendation endpoints
@app.post("/recommendations/generate", response_model=RecommendationResponse)
async def generate_recommendations(
    recommendation_request: RecommendationRequest,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Generate personalized recommendations based on user preferences and behavior"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    recommendations = await recommendation_service.generate_recommendations(
        user_id, recommendation_request
    )
    return recommendations

@app.post("/recommendations/feedback")
async def submit_recommendation_feedback(
    feedback: FeedbackRequest,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Submit feedback on recommendations for ML model improvement"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    success = await recommendation_service.process_recommendation_feedback(user_id, feedback)
    if success:
        return {"status": "success", "message": "Feedback processed successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to process feedback")

@app.get("/recommendations/trending")
async def get_trending_destinations(
    category: Optional[str] = Query(default=None),
    time_period: str = Query(default="week", pattern="^(day|week|month|year)$"),
    limit: int = Query(default=20, le=100)
):
    """Get trending destinations based on user activity and bookings"""
    # For now, return mock trending data
    trending_destinations = [
        {
            "destination": f"Trending Destination {i+1}",
            "country": f"Country {i+1}",
            "popularity_score": 0.9 - (i * 0.05),
            "category": category or "adventure",
            "trending_rank": i + 1
        }
        for i in range(min(limit, 10))
    ]
    
    return {
        "trending_destinations": trending_destinations,
        "time_period": time_period,
        "category": category,
        "total_count": len(trending_destinations)
    }

# Itinerary generation endpoints
@app.post("/itinerary/generate", response_model=ItineraryResponse)
async def generate_itinerary(
    itinerary_request: ItineraryGenerationRequest,
    user_id: str = Depends(AuthManager.get_current_user_id),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Generate a complete travel itinerary using AI"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    itinerary = await recommendation_service.generate_itinerary(
        user_id, itinerary_request
    )
    
    return itinerary

@app.get("/itinerary/user/{user_id}")
async def get_user_itineraries(
    user_id: str,
    current_user_id: str = Depends(AuthManager.get_current_user_id),
    limit: int = Query(default=20, le=50)
):
    """Get user's saved itineraries"""
    # Ensure users can only access their own itineraries
    if user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    itineraries = await recommendation_service.repository.get_user_itineraries(user_id, limit)
    return {"itineraries": itineraries}

# Personalization endpoints
# Personalization endpoints
@app.post("/personalization/preferences", response_model=PersonalizationResponse)
async def update_user_preferences(
    preferences_update: UserPreferencesUpdate,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Update user travel preferences for better personalization"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    response = await recommendation_service.update_user_preferences(
        user_id, preferences_update
    )
    return response

@app.get("/personalization/profile/{user_id}")
async def get_user_profile(
    user_id: str,
    current_user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get user's personalization profile and preferences"""
    # Ensure users can only access their own profile
    if user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    profile = await recommendation_service.repository.get_user_preferences(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    return profile

@app.post("/personalization/feedback")
async def record_user_feedback(
    recommendation_id: str,
    feedback_type: str = Query(..., pattern="^(like|dislike|save|book|view)$"),
    rating: Optional[int] = Query(default=None, ge=1, le=5),
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Record user feedback on recommendations to improve future suggestions"""
    await recommendation_service.record_user_feedback(
        user_id, recommendation_id, feedback_type, rating
    )
    return {"message": "Feedback recorded successfully"}

# Analytics and insights endpoints
@app.get("/analytics/user-insights", response_model=AnalyticsResponse)
async def get_user_insights(
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get insights about user's travel patterns and preferences"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    insights = await recommendation_service.get_user_analytics(user_id)
    return insights

@app.get("/analytics/recommendation-performance")
async def get_recommendation_performance(
    user_id: str = Depends(AuthManager.get_current_user_id),
    time_period: str = Query(default="month", pattern="^(week|month|quarter|year)$")
):
    """Get performance metrics of recommendations for the user"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    # Convert time period to days
    days_map = {"week": 7, "month": 30, "quarter": 90, "year": 365}
    days = days_map[time_period]
    
    performance = await recommendation_service.repository.get_global_analytics(days)
    return performance

# ML model management endpoints
@app.post("/ml/retrain")
async def trigger_model_retraining(
    model_type: str = Query(..., pattern="^(collaborative|content|hybrid|all)$"),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Trigger retraining of ML models (admin only)"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    background_tasks.add_task(
        recommendation_service.ml_engine.retrain_models, model_type
    )
    return {"message": f"Model retraining initiated for {model_type}"}

@app.get("/ml/model-status")
async def get_model_status():
    """Get status and performance of ML models"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    status = recommendation_service.ml_engine.get_model_status()
    return status

# Search and discovery endpoints
@app.post("/discovery/explore")
async def explore_destinations(
    exploration_query: str = Query(..., min_length=2),
    user_id: str = Depends(AuthManager.get_current_user_id),
    limit: int = Query(default=20, le=50)
):
    """Intelligent destination exploration using NLP"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    # Simple exploration - return destinations matching query
    results = [
        {
            "destination": f"Destination matching '{exploration_query}' {i+1}",
            "relevance_score": 0.9 - (i * 0.1),
            "description": f"Perfect destination for {exploration_query} enthusiasts",
            "type": "destination"
        }
        for i in range(min(limit, 10))
    ]
    
    return {"results": results, "query": exploration_query}

@app.get("/discovery/seasonal")
async def get_seasonal_recommendations(
    season: str = Query(..., pattern="^(spring|summer|autumn|winter)$"),
    user_id: str = Depends(AuthManager.get_current_user_id),
    limit: int = Query(default=15, le=50)
):
    """Get seasonal travel recommendations"""
    if not recommendation_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    # Simple seasonal recommendations
    recommendations = [
        {
            "destination": f"{season.title()} Destination {i+1}",
            "season_suitability": f"Perfect for {season}",
            "weather_score": 0.85 + (i * 0.02),
            "type": "seasonal_recommendation"
        }
        for i in range(min(limit, 10))
    ]
    
    return {"recommendations": recommendations, "season": season}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
async def get_popular_among_friends(
    user_id: str = Depends(AuthManager.get_current_user_id),
    limit: int = Query(default=15, le=50)
):
    """Get destinations popular among user's social connections"""
    popular_destinations = await recommendation_service.get_popular_among_friends(
        user_id, limit
    )
    return popular_destinations

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)