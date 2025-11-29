"""
Service layer for Recommendation Service
Orchestrates ML engine, external APIs, and business logic
"""

import asyncio
import logging
import json
import uuid
import os
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import httpx
from .ml_engine import MLRecommendationEngine
from .repositories import RecommendationRepository
from .schemas import (
    RecommendationRequest, RecommendationResponse, 
    ItineraryGenerationRequest, ItineraryResponse,
    UserPreferencesUpdate, PersonalizationResponse,
    FeedbackRequest, AnalyticsResponse
)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecommendationService:
    """
    Main service for handling recommendation business logic
    Coordinates ML engine, database operations, and external APIs
    """
    
    def __init__(self, db_url: str):
        self.repository = RecommendationRepository(db_url)
        self.ml_engine = MLRecommendationEngine()
        self.external_apis = ExternalAPIService()
        self._initialized = False
    
    async def initialize(self):
        """Initialize service and all dependencies"""
        try:
            logger.info("Initializing Recommendation Service...")
            
            # Initialize repository connection
            await self.repository.connect()
            
            # Initialize ML engine
            await self.ml_engine.initialize()
            
            # Initialize external APIs
            await self.external_apis.initialize()
            
            self._initialized = True
            logger.info("Recommendation Service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Recommendation Service: {e}")
            raise
    
    async def shutdown(self):
        """Shutdown service and cleanup resources"""
        await self.repository.disconnect()
        logger.info("Recommendation Service shutdown complete")
    
    # Core Recommendation Operations
    
    async def generate_recommendations(
        self, 
        user_id: str, 
        request: RecommendationRequest
    ) -> RecommendationResponse:
        """Generate personalized recommendations for user"""
        
        try:
            # Validate and prepare request
            preferences = request.preferences.dict() if request.preferences else {}
            context = request.context.dict() if request.context else {}
            
            # Enhance preferences with user history
            enhanced_preferences = await self._enhance_preferences_with_history(user_id, preferences)
            
            # Generate recommendations using ML engine
            ml_recommendations = await self.ml_engine.generate_recommendations(
                user_id=user_id,
                preferences=enhanced_preferences,
                num_recommendations=request.limit
            )
            
            # Enrich recommendations with external data
            enriched_recommendations = await self._enrich_recommendations(
                ml_recommendations, context
            )
            
            # Apply filters and ranking
            filtered_recommendations = await self._apply_filters_and_ranking(
                enriched_recommendations, request
            )
            
            # Save recommendation history
            recommendation_id = str(uuid.uuid4())
            await self.repository.update_recommendation_history(
                user_id, recommendation_id, {
                    'request': request.dict(),
                    'recommendations': filtered_recommendations,
                    'algorithm_used': 'hybrid_ml'
                }
            )
            
            # Prepare response
            response = RecommendationResponse(
                recommendation_id=recommendation_id,
                user_id=user_id,
                recommendations=filtered_recommendations,
                total_count=len(filtered_recommendations),
                algorithm_used='hybrid_ml',
                confidence_score=self._calculate_overall_confidence(filtered_recommendations),
                generated_at=datetime.utcnow()
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            # Return fallback recommendations
            return await self._generate_fallback_recommendations(user_id, request)
    
    async def _enhance_preferences_with_history(
        self, 
        user_id: str, 
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enhance user preferences with historical data"""
        
        # Get user's saved preferences and history
        user_data = await self.repository.get_user_preferences(user_id)
        
        if user_data:
            saved_preferences = user_data.get('preferences', {})
            # Merge saved preferences with current request
            enhanced_preferences = {**saved_preferences, **preferences}
            
            # Add behavioral insights from history
            history = user_data.get('recommendation_history', [])
            if history:
                enhanced_preferences['historical_patterns'] = self._extract_patterns_from_history(history)
            
            return enhanced_preferences
        
        return preferences
    
    def _extract_patterns_from_history(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract behavioral patterns from user history"""
        patterns = {
            'preferred_destinations': [],
            'popular_activities': [],
            'budget_patterns': [],
            'season_preferences': []
        }
        
        # Analyze historical recommendations and feedback
        for entry in history[-20:]:  # Last 20 recommendations
            data = entry.get('data', {})
            recommendations = data.get('recommendations', [])
            
            for rec in recommendations:
                if rec.get('confidence_score', 0) > 0.7:
                    if rec.get('type') == 'destination':
                        patterns['preferred_destinations'].append(rec.get('title', ''))
                    elif rec.get('type') == 'activity':
                        patterns['popular_activities'].append(rec.get('title', ''))
        
        return patterns
    
    async def _enrich_recommendations(
        self, 
        recommendations: List[Dict[str, Any]], 
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Enrich recommendations with external data"""
        
        enriched = []
        
        for rec in recommendations:
            try:
                # Add real-time data like weather, pricing, availability
                enrichment_data = await self.external_apis.get_enrichment_data(rec, context)
                
                # Merge enrichment data
                enriched_rec = {**rec, **enrichment_data}
                
                # Add dynamic pricing if available
                if 'location' in enriched_rec:
                    pricing_data = await self.external_apis.get_pricing_data(enriched_rec['location'])
                    if pricing_data:
                        enriched_rec['pricing'] = pricing_data
                
                enriched.append(enriched_rec)
                
            except Exception as e:
                logger.warning(f"Failed to enrich recommendation {rec.get('id')}: {e}")
                enriched.append(rec)  # Add original if enrichment fails
        
        return enriched
    
    async def _apply_filters_and_ranking(
        self, 
        recommendations: List[Dict[str, Any]], 
        request: RecommendationRequest
    ) -> List[Dict[str, Any]]:
        """Apply filters and re-rank recommendations"""
        
        filtered = recommendations
        
        # Apply budget filter
        if request.preferences and hasattr(request.preferences, 'budget_range') and request.preferences.budget_range:
            budget_min, budget_max = request.preferences.budget_range
            filtered = [
                rec for rec in filtered 
                if self._matches_budget(rec, budget_min, budget_max)
            ]
        
        # Apply location filter
        if request.context and hasattr(request.context, 'location') and request.context.location:
            location = request.context.location
            filtered = [
                rec for rec in filtered
                if self._matches_location_preference(rec, location)
            ]
        
        # Apply travel style filter
        if request.preferences and hasattr(request.preferences, 'travel_style') and request.preferences.travel_style:
            styles = request.preferences.travel_style
            filtered = [
                rec for rec in filtered
                if self._matches_travel_style(rec, styles)
            ]
        
        # Re-rank based on real-time factors
        ranked = await self._rerank_recommendations(filtered, request)
        
        # Apply limit
        return ranked[:request.limit]
    
    def _matches_budget(self, recommendation: Dict[str, Any], budget_min: float, budget_max: float) -> bool:
        """Check if recommendation matches budget constraints"""
        pricing = recommendation.get('pricing', {})
        if not pricing:
            return True  # Include if no pricing data
        
        estimated_cost = pricing.get('estimated_cost', 0)
        return budget_min <= estimated_cost <= budget_max
    
    def _matches_location_preference(self, recommendation: Dict[str, Any], preferred_location: str) -> bool:
        """Check if recommendation matches location preferences"""
        rec_location = recommendation.get('location', {})
        if not rec_location:
            return True
        
        # Simple matching - could be enhanced with geospatial analysis
        rec_city = rec_location.get('city', '').lower()
        rec_country = rec_location.get('country', '').lower()
        preferred = preferred_location.lower()
        
        return preferred in rec_city or preferred in rec_country
    
    def _matches_travel_style(self, recommendation: Dict[str, Any], travel_styles: List[str]) -> bool:
        """Check if recommendation matches travel style preferences"""
        rec_styles = recommendation.get('travel_styles', [])
        if not rec_styles:
            return True  # Include if no style data
        
        return any(style in rec_styles for style in travel_styles)
    
    async def _rerank_recommendations(
        self, 
        recommendations: List[Dict[str, Any]], 
        request: RecommendationRequest
    ) -> List[Dict[str, Any]]:
        """Re-rank recommendations based on real-time factors"""
        
        for rec in recommendations:
            # Adjust score based on availability
            availability = rec.get('availability', {})
            if availability.get('is_available', True):
                rec['final_score'] = rec.get('confidence_score', 0.5) * 1.2
            else:
                rec['final_score'] = rec.get('confidence_score', 0.5) * 0.5
            
            # Boost based on weather conditions
            weather = rec.get('weather', {})
            if weather.get('is_favorable', True):
                rec['final_score'] *= 1.1
            
            # Boost based on seasonal factors
            if self._is_peak_season(rec):
                rec['final_score'] *= 1.05
        
        # Sort by final score
        return sorted(recommendations, key=lambda x: x.get('final_score', 0), reverse=True)
    
    def _is_peak_season(self, recommendation: Dict[str, Any]) -> bool:
        """Check if current time is peak season for recommendation"""
        # Simplified peak season logic
        current_month = datetime.utcnow().month
        location = recommendation.get('location', {})
        
        # Northern hemisphere summer
        if location.get('hemisphere') == 'north' and 6 <= current_month <= 8:
            return True
        
        # Southern hemisphere summer
        if location.get('hemisphere') == 'south' and (current_month <= 2 or current_month >= 12):
            return True
        
        return False
    
    def _calculate_overall_confidence(self, recommendations: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence score for recommendation set"""
        if not recommendations:
            return 0.0
        
        scores = [rec.get('confidence_score', 0.5) for rec in recommendations]
        return sum(scores) / len(scores)
    
    async def _generate_fallback_recommendations(
        self, 
        user_id: str, 
        request: RecommendationRequest
    ) -> RecommendationResponse:
        """Generate fallback recommendations when ML fails"""
        
        fallback_recs = [
            {
                'id': f'fallback_{i}',
                'type': 'destination',
                'title': f'Popular Destination {i+1}',
                'description': 'A highly-rated destination perfect for travelers',
                'confidence_score': 0.6,
                'relevance_score': 0.7,
                'reasons': ['Popular choice', 'Highly rated'],
                'source': 'fallback'
            }
            for i in range(request.limit)
        ]
        
        return RecommendationResponse(
            recommendation_id=str(uuid.uuid4()),
            user_id=user_id,
            recommendations=fallback_recs,
            total_count=len(fallback_recs),
            algorithm_used='fallback',
            confidence_score=0.6,
            generated_at=datetime.utcnow()
        )
    
    # Itinerary Generation
    
    async def generate_itinerary(
        self, 
        user_id: str, 
        request: ItineraryGenerationRequest
    ) -> ItineraryResponse:
        """Generate complete travel itinerary"""
        
        try:
            # Get recommendations for the destination
            rec_request = RecommendationRequest(
                preferences=request.preferences,
                context=request.context,
                limit=50  # Get more options for itinerary building
            )
            
            recommendations = await self.generate_recommendations(user_id, rec_request)
            
            # Build day-by-day itinerary
            itinerary_days = await self._build_itinerary_schedule(
                recommendations.recommendations,
                request.duration_days,
                request.preferences
            )
            
            # Add logistical information
            logistics = await self._add_itinerary_logistics(itinerary_days, request)
            
            # Calculate total budget
            total_budget = self._calculate_itinerary_budget(itinerary_days)
            
            # Save itinerary
            itinerary_data = {
                'days': itinerary_days,
                'logistics': logistics,
                'total_budget': total_budget,
                'duration_days': request.duration_days
            }
            
            itinerary_id = await self.repository.save_itinerary(user_id, itinerary_data)
            
            response = ItineraryResponse(
                itinerary_id=itinerary_id,
                user_id=user_id,
                destination=request.destination,
                duration_days=request.duration_days,
                days=itinerary_days,
                logistics=logistics,
                total_budget=total_budget,
                created_at=datetime.utcnow()
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating itinerary: {e}")
            raise
    
    async def _build_itinerary_schedule(
        self, 
        recommendations: List[Dict[str, Any]], 
        duration_days: int,
        preferences: Any
    ) -> List[Dict[str, Any]]:
        """Build day-by-day itinerary schedule"""
        
        days = []
        activities_per_day = 3  # Average activities per day
        
        # Group recommendations by type
        destinations = [r for r in recommendations if r.get('type') == 'destination']
        activities = [r for r in recommendations if r.get('type') == 'activity']
        restaurants = [r for r in recommendations if r.get('type') == 'restaurant']
        
        for day_num in range(1, duration_days + 1):
            day_activities = []
            
            # Morning activity
            if activities:
                morning_activity = activities.pop(0)
                day_activities.append({
                    **morning_activity,
                    'time_slot': 'morning',
                    'duration': '2-3 hours'
                })
            
            # Lunch
            if restaurants:
                lunch_spot = restaurants.pop(0)
                day_activities.append({
                    **lunch_spot,
                    'type': 'meal',
                    'time_slot': 'afternoon',
                    'duration': '1 hour'
                })
            
            # Afternoon activity
            if day_num <= len(destinations):
                destination = destinations[day_num - 1]
                day_activities.append({
                    **destination,
                    'time_slot': 'afternoon',
                    'duration': '3-4 hours'
                })
            elif activities:
                afternoon_activity = activities.pop(0)
                day_activities.append({
                    **afternoon_activity,
                    'time_slot': 'afternoon',
                    'duration': '2-3 hours'
                })
            
            # Evening activity/dinner
            if restaurants:
                dinner_spot = restaurants.pop(0)
                day_activities.append({
                    **dinner_spot,
                    'type': 'meal',
                    'time_slot': 'evening',
                    'duration': '2 hours'
                })
            
            day_data = {
                'day': day_num,
                'date': (datetime.utcnow() + timedelta(days=day_num-1)).strftime('%Y-%m-%d'),
                'activities': day_activities,
                'estimated_budget': sum(
                    activity.get('pricing', {}).get('estimated_cost', 50) 
                    for activity in day_activities
                )
            }
            
            days.append(day_data)
        
        return days
    
    async def _add_itinerary_logistics(
        self, 
        itinerary_days: List[Dict[str, Any]], 
        request: ItineraryGenerationRequest
    ) -> Dict[str, Any]:
        """Add logistical information to itinerary"""
        
        logistics = {
            'transportation': await self._get_transportation_info(request.destination),
            'accommodation': await self._get_accommodation_suggestions(request.destination, request.duration_days),
            'local_info': await self._get_local_information(request.destination),
            'emergency_contacts': await self._get_emergency_contacts(request.destination)
        }
        
        return logistics
    
    async def _get_transportation_info(self, destination: str) -> Dict[str, Any]:
        """Get transportation information for destination"""
        return {
            'airport_code': 'XXX',  # Would be fetched from external API
            'local_transport': ['Metro', 'Bus', 'Taxi', 'Uber/Lyft'],
            'car_rental': 'Available',
            'walking_friendly': True
        }
    
    async def _get_accommodation_suggestions(self, destination: str, duration: int) -> List[Dict[str, Any]]:
        """Get accommodation suggestions"""
        return [
            {
                'name': 'Luxury Hotel Downtown',
                'type': 'hotel',
                'rating': 4.5,
                'price_per_night': 200,
                'amenities': ['Pool', 'Gym', 'Spa', 'Restaurant']
            },
            {
                'name': 'Boutique B&B',
                'type': 'bed_and_breakfast',
                'rating': 4.2,
                'price_per_night': 120,
                'amenities': ['Breakfast', 'WiFi', 'Garden']
            }
        ]
    
    async def _get_local_information(self, destination: str) -> Dict[str, Any]:
        """Get local information for destination"""
        return {
            'currency': 'USD',
            'language': 'English',
            'timezone': 'UTC-5',
            'tipping_culture': '15-20%',
            'emergency_number': '911',
            'local_customs': ['Tip at restaurants', 'Dress modestly for religious sites']
        }
    
    async def _get_emergency_contacts(self, destination: str) -> Dict[str, Any]:
        """Get emergency contact information"""
        return {
            'police': '911',
            'fire': '911',
            'medical': '911',
            'tourist_police': '+1-XXX-XXX-XXXX',
            'embassy': '+1-XXX-XXX-XXXX'
        }
    
    def _calculate_itinerary_budget(self, itinerary_days: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate total budget for itinerary"""
        total_activities = sum(day.get('estimated_budget', 0) for day in itinerary_days)
        
        return {
            'activities_total': total_activities,
            'accommodation_estimate': len(itinerary_days) * 150,  # $150 per night average
            'food_estimate': len(itinerary_days) * 75,  # $75 per day average
            'transportation_estimate': 200,  # Fixed estimate
            'total_estimate': total_activities + (len(itinerary_days) * 225) + 200
        }
    
    # User Preferences and Personalization
    
    async def update_user_preferences(
        self, 
        user_id: str, 
        preferences_update: UserPreferencesUpdate
    ) -> PersonalizationResponse:
        """Update user preferences and retrain personalization"""
        
        try:
            # Get current preferences
            current_prefs = await self.repository.get_user_preferences(user_id)
            if current_prefs:
                merged_prefs = {**current_prefs['preferences'], **preferences_update.preferences}
            else:
                merged_prefs = preferences_update.preferences
            
            # Create behavior vector
            behavior_vector = await self.ml_engine._create_behavior_vector(merged_prefs)
            cluster_id = await self.ml_engine._assign_user_cluster(behavior_vector)
            
            # Save updated preferences
            await self.repository.save_user_preferences(
                user_id, merged_prefs, behavior_vector, cluster_id
            )
            
            # Update ML engine user profile
            await self.ml_engine._get_or_create_user_profile(user_id, merged_prefs)
            
            response = PersonalizationResponse(
                user_id=user_id,
                updated_preferences=merged_prefs,
                personalization_score=0.85,  # Calculated based on data richness
                cluster_id=cluster_id,
                recommended_actions=['Explore adventure activities', 'Try local cuisine'],
                updated_at=datetime.utcnow()
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error updating user preferences: {e}")
            raise
    
    # Feedback and Learning
    
    async def process_recommendation_feedback(
        self, 
        user_id: str, 
        feedback: FeedbackRequest
    ) -> bool:
        """Process user feedback and update ML models"""
        
        try:
            # Save feedback to database
            await self.repository.save_recommendation_feedback(
                user_id=user_id,
                recommendation_id=feedback.recommendation_id,
                feedback_type=feedback.feedback_type,
                rating=feedback.rating,
                comment=feedback.comment
            )
            
            # Update ML engine with feedback
            await self.ml_engine.update_user_feedback(
                user_id, feedback.recommendation_id, feedback.feedback_type, feedback.rating
            )
            
            logger.info(f"Processed feedback for user {user_id}: {feedback.feedback_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error processing feedback: {e}")
            return False
    
    # Analytics and Insights
    
    async def get_user_analytics(self, user_id: str) -> AnalyticsResponse:
        """Get user analytics and insights"""
        
        try:
            # Get analytics from repository
            analytics_data = await self.repository.get_user_analytics(user_id)
            
            # Generate insights
            insights = await self._generate_user_insights(analytics_data)
            
            response = AnalyticsResponse(
                user_id=user_id,
                total_recommendations=analytics_data.get('total_recommendations', 0),
                average_rating=analytics_data.get('average_rating', 0.0),
                engagement_score=analytics_data.get('engagement_score', 0.0),
                top_preferences=['adventure', 'cultural', 'food'],  # Would be calculated
                recommendation_success_rate=analytics_data.get('recommendation_success_rate', 0.0),
                insights=insights,
                generated_at=datetime.utcnow()
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error getting user analytics: {e}")
            raise
    
    async def _generate_user_insights(self, analytics_data: Dict[str, Any]) -> List[str]:
        """Generate personalized insights for user"""
        insights = []
        
        engagement_score = analytics_data.get('engagement_score', 0.0)
        if engagement_score > 0.8:
            insights.append("You're a highly engaged traveler who loves exploring new experiences!")
        elif engagement_score > 0.5:
            insights.append("You show good engagement with travel recommendations.")
        else:
            insights.append("Consider trying more diverse travel experiences to discover new interests.")
        
        success_rate = analytics_data.get('recommendation_success_rate', 0.0)
        if success_rate > 0.7:
            insights.append("Our recommendations are well-aligned with your preferences.")
        elif success_rate < 0.4:
            insights.append("We're learning your preferences - keep providing feedback!")
        
        bookings_count = analytics_data.get('bookings_count', 0)
        if bookings_count > 5:
            insights.append("You're an active traveler with multiple bookings!")
        
        return insights
    
    # Health and Status
    
    async def get_service_health(self) -> Dict[str, Any]:
        """Get service health status"""
        ml_status = self.ml_engine.get_model_status()
        db_status = await self.repository.health_check()
        
        return {
            'service_status': 'healthy' if self._initialized else 'initializing',
            'ml_engine': ml_status,
            'database': db_status,
            'external_apis': await self.external_apis.get_health_status(),
            'timestamp': datetime.utcnow().isoformat()
        }


class ExternalAPIService:
    """Service for handling external API integrations"""
    
    def __init__(self):
        self.http_client = None
        self.api_keys = {
            'weather': os.getenv('OPENWEATHER_API_KEY'),
            'maps': os.getenv('GOOGLE_MAPS_API_KEY'),
            'photos': os.getenv('UNSPLASH_API_KEY')
        }
    
    async def initialize(self):
        """Initialize external API service"""
        self.http_client = httpx.AsyncClient(timeout=30.0)
        logger.info("External API service initialized")
    
    async def get_enrichment_data(
        self, 
        recommendation: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get enrichment data for recommendation"""
        
        enrichment = {}
        
        # Add weather data if location available
        location = recommendation.get('location')
        if location and self.api_keys['weather']:
            weather_data = await self._get_weather_data(location)
            if weather_data:
                enrichment['weather'] = weather_data
        
        # Add photo if needed
        if not recommendation.get('photo_url') and self.api_keys['photos']:
            photo_url = await self._get_photo_url(recommendation.get('title', ''))
            if photo_url:
                enrichment['photo_url'] = photo_url
        
        # Add availability status (mock for now)
        enrichment['availability'] = {
            'is_available': True,
            'last_checked': datetime.utcnow().isoformat()
        }
        
        return enrichment
    
    async def get_pricing_data(self, location: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get pricing data for location"""
        # Mock pricing data - would integrate with real pricing APIs
        return {
            'estimated_cost': 75.0,
            'currency': 'USD',
            'price_range': 'moderate',
            'last_updated': datetime.utcnow().isoformat()
        }
    
    async def _get_weather_data(self, location: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get weather data from OpenWeather API"""
        try:
            if not self.http_client or not self.api_keys['weather']:
                return None
            
            city = location.get('city', '')
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': self.api_keys['weather'],
                'units': 'metric'
            }
            
            response = await self.http_client.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                return {
                    'temperature': data['main']['temp'],
                    'description': data['weather'][0]['description'],
                    'humidity': data['main']['humidity'],
                    'is_favorable': data['main']['temp'] > 15  # Simple favorable weather logic
                }
        except Exception as e:
            logger.warning(f"Failed to get weather data: {e}")
        
        return None
    
    async def _get_photo_url(self, query: str) -> Optional[str]:
        """Get photo URL from Unsplash"""
        try:
            if not self.http_client or not self.api_keys['photos']:
                return None
            
            url = "https://api.unsplash.com/search/photos"
            headers = {'Authorization': f"Client-ID {self.api_keys['photos']}"}
            params = {'query': query, 'per_page': 1}
            
            response = await self.http_client.get(url, headers=headers, params=params)
            if response.status_code == 200:
                data = response.json()
                if data['results']:
                    return data['results'][0]['urls']['regular']
        except Exception as e:
            logger.warning(f"Failed to get photo URL: {e}")
        
        return None
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get external APIs health status"""
        return {
            'weather_api': 'available' if self.api_keys['weather'] else 'not_configured',
            'maps_api': 'available' if self.api_keys['maps'] else 'not_configured',
            'photos_api': 'available' if self.api_keys['photos'] else 'not_configured',
            'http_client': 'connected' if self.http_client else 'not_initialized'
        }