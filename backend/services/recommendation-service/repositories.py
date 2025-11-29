"""
Repository layer for Recommendation Service
Handles data persistence for recommendations, user preferences, and ML models
"""

import asyncio
import asyncpg
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import asdict
import numpy as np
import pickle
import os

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecommendationRepository:
    """Repository for recommendation-related data operations"""
    
    def __init__(self, db_url: str):
        self.db_url = db_url
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Establish database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                self.db_url,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            logger.info("Connected to recommendation database")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Disconnected from recommendation database")
    
    # User Preferences Operations
    
    async def get_user_preferences(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user preferences and behavior data"""
        query = """
            SELECT user_id, preferences, behavior_vector, cluster_id, 
                   last_updated, recommendation_history
            FROM recommendations.user_preferences 
            WHERE user_id = $1
        """
        
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(query, user_id)
            
            if row:
                return {
                    'user_id': row['user_id'],
                    'preferences': json.loads(row['preferences']) if row['preferences'] else {},
                    'behavior_vector': pickle.loads(row['behavior_vector']) if row['behavior_vector'] else None,
                    'cluster_id': row['cluster_id'],
                    'last_updated': row['last_updated'],
                    'recommendation_history': json.loads(row['recommendation_history']) if row['recommendation_history'] else []
                }
            return None
    
    async def save_user_preferences(
        self, 
        user_id: str, 
        preferences: Dict[str, Any],
        behavior_vector: Optional[np.ndarray] = None,
        cluster_id: Optional[int] = None
    ) -> bool:
        """Save or update user preferences"""
        query = """
            INSERT INTO recommendations.user_preferences 
            (user_id, preferences, behavior_vector, cluster_id, last_updated, recommendation_history)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (user_id) 
            DO UPDATE SET 
                preferences = $2,
                behavior_vector = $3,
                cluster_id = $4,
                last_updated = $5
        """
        
        try:
            behavior_data = pickle.dumps(behavior_vector) if behavior_vector is not None else None
            
            async with self.pool.acquire() as conn:
                await conn.execute(
                    query,
                    user_id,
                    json.dumps(preferences),
                    behavior_data,
                    cluster_id,
                    datetime.utcnow(),
                    json.dumps([])  # Initialize empty recommendation history
                )
            return True
            
        except Exception as e:
            logger.error(f"Failed to save user preferences: {e}")
            return False
    
    async def update_recommendation_history(
        self, 
        user_id: str, 
        recommendation_id: str,
        recommendation_data: Dict[str, Any]
    ) -> bool:
        """Update user's recommendation history"""
        try:
            # Get current history
            current_prefs = await self.get_user_preferences(user_id)
            if not current_prefs:
                return False
            
            history = current_prefs.get('recommendation_history', [])
            
            # Add new recommendation with timestamp
            new_entry = {
                'recommendation_id': recommendation_id,
                'data': recommendation_data,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'generated'
            }
            
            history.append(new_entry)
            
            # Keep only last 100 recommendations
            if len(history) > 100:
                history = history[-100:]
            
            # Update database
            query = """
                UPDATE recommendations.user_preferences 
                SET recommendation_history = $1, last_updated = $2
                WHERE user_id = $3
            """
            
            async with self.pool.acquire() as conn:
                await conn.execute(query, json.dumps(history), datetime.utcnow(), user_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to update recommendation history: {e}")
            return False
    
    # Recommendation Feedback Operations
    
    async def save_recommendation_feedback(
        self,
        user_id: str,
        recommendation_id: str,
        feedback_type: str,
        rating: Optional[int] = None,
        comment: Optional[str] = None
    ) -> bool:
        """Save user feedback on recommendations"""
        query = """
            INSERT INTO recommendations.recommendation_feedback 
            (user_id, recommendation_id, feedback_type, rating, comment, created_at)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (user_id, recommendation_id) 
            DO UPDATE SET 
                feedback_type = $3,
                rating = $4,
                comment = $5,
                updated_at = $6
        """
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    query,
                    user_id,
                    recommendation_id,
                    feedback_type,
                    rating,
                    comment,
                    datetime.utcnow()
                )
            return True
            
        except Exception as e:
            logger.error(f"Failed to save recommendation feedback: {e}")
            return False
    
    async def get_recommendation_feedback(
        self,
        user_id: Optional[str] = None,
        recommendation_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get recommendation feedback data"""
        
        if user_id and recommendation_id:
            query = """
                SELECT * FROM recommendations.recommendation_feedback 
                WHERE user_id = $1 AND recommendation_id = $2
                ORDER BY created_at DESC
            """
            params = [user_id, recommendation_id]
        elif user_id:
            query = """
                SELECT * FROM recommendations.recommendation_feedback 
                WHERE user_id = $1
                ORDER BY created_at DESC
                LIMIT $2
            """
            params = [user_id, limit]
        elif recommendation_id:
            query = """
                SELECT * FROM recommendations.recommendation_feedback 
                WHERE recommendation_id = $1
                ORDER BY created_at DESC
                LIMIT $2
            """
            params = [recommendation_id, limit]
        else:
            query = """
                SELECT * FROM recommendations.recommendation_feedback 
                ORDER BY created_at DESC
                LIMIT $1
            """
            params = [limit]
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(query, *params)
                
                feedback_list = []
                for row in rows:
                    feedback_list.append({
                        'user_id': row['user_id'],
                        'recommendation_id': row['recommendation_id'],
                        'feedback_type': row['feedback_type'],
                        'rating': row['rating'],
                        'comment': row['comment'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return feedback_list
                
        except Exception as e:
            logger.error(f"Failed to get recommendation feedback: {e}")
            return []
    
    # Itinerary Operations
    
    async def save_itinerary(
        self,
        user_id: str,
        itinerary_data: Dict[str, Any],
        itinerary_id: Optional[str] = None
    ) -> Optional[str]:
        """Save generated itinerary"""
        query = """
            INSERT INTO recommendations.itineraries 
            (user_id, itinerary_data, status, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING itinerary_id
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    user_id,
                    json.dumps(itinerary_data),
                    'generated',
                    datetime.utcnow(),
                    datetime.utcnow()
                )
                return str(row['itinerary_id'])
                
        except Exception as e:
            logger.error(f"Failed to save itinerary: {e}")
            return None
    
    async def get_user_itineraries(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get user's itineraries"""
        query = """
            SELECT itinerary_id, itinerary_data, status, created_at, updated_at
            FROM recommendations.itineraries 
            WHERE user_id = $1
            ORDER BY created_at DESC
            LIMIT $2
        """
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(query, user_id, limit)
                
                itineraries = []
                for row in rows:
                    itineraries.append({
                        'itinerary_id': str(row['itinerary_id']),
                        'itinerary_data': json.loads(row['itinerary_data']),
                        'status': row['status'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return itineraries
                
        except Exception as e:
            logger.error(f"Failed to get user itineraries: {e}")
            return []
    
    async def update_itinerary_status(self, itinerary_id: str, status: str) -> bool:
        """Update itinerary status (e.g., booked, cancelled)"""
        query = """
            UPDATE recommendations.itineraries 
            SET status = $1, updated_at = $2
            WHERE itinerary_id = $3
        """
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(query, status, datetime.utcnow(), itinerary_id)
            return True
            
        except Exception as e:
            logger.error(f"Failed to update itinerary status: {e}")
            return False
    
    # Analytics and Model Data Operations
    
    async def get_user_analytics(self, user_id: str) -> Dict[str, Any]:
        """Get user analytics data for ML insights"""
        analytics_query = """
            SELECT 
                COUNT(*) as total_recommendations,
                AVG(CASE WHEN rf.rating IS NOT NULL THEN rf.rating ELSE NULL END) as avg_rating,
                COUNT(CASE WHEN rf.feedback_type = 'like' THEN 1 END) as likes_count,
                COUNT(CASE WHEN rf.feedback_type = 'dislike' THEN 1 END) as dislikes_count,
                COUNT(CASE WHEN rf.feedback_type = 'book' THEN 1 END) as bookings_count,
                COUNT(CASE WHEN rf.feedback_type = 'save' THEN 1 END) as saves_count
            FROM recommendations.user_preferences up
            LEFT JOIN recommendations.recommendation_feedback rf ON up.user_id = rf.user_id
            WHERE up.user_id = $1
            GROUP BY up.user_id
        """
        
        itinerary_query = """
            SELECT COUNT(*) as total_itineraries,
                   COUNT(CASE WHEN status = 'booked' THEN 1 END) as booked_itineraries
            FROM recommendations.itineraries
            WHERE user_id = $1
        """
        
        try:
            async with self.pool.acquire() as conn:
                analytics_row = await conn.fetchrow(analytics_query, user_id)
                itinerary_row = await conn.fetchrow(itinerary_query, user_id)
                
                analytics = {
                    'user_id': user_id,
                    'total_recommendations': analytics_row['total_recommendations'] if analytics_row else 0,
                    'average_rating': float(analytics_row['avg_rating']) if analytics_row and analytics_row['avg_rating'] else 0.0,
                    'likes_count': analytics_row['likes_count'] if analytics_row else 0,
                    'dislikes_count': analytics_row['dislikes_count'] if analytics_row else 0,
                    'bookings_count': analytics_row['bookings_count'] if analytics_row else 0,
                    'saves_count': analytics_row['saves_count'] if analytics_row else 0,
                    'total_itineraries': itinerary_row['total_itineraries'] if itinerary_row else 0,
                    'booked_itineraries': itinerary_row['booked_itineraries'] if itinerary_row else 0,
                    'engagement_score': 0.0,
                    'recommendation_success_rate': 0.0
                }
                
                # Calculate derived metrics
                total_feedback = analytics['likes_count'] + analytics['dislikes_count']
                if total_feedback > 0:
                    analytics['recommendation_success_rate'] = analytics['likes_count'] / total_feedback
                
                # Simple engagement score calculation
                engagement_factors = [
                    analytics['likes_count'] * 2,
                    analytics['saves_count'] * 1.5,
                    analytics['bookings_count'] * 5,
                    analytics['total_itineraries'] * 3
                ]
                analytics['engagement_score'] = sum(engagement_factors) / max(analytics['total_recommendations'], 1)
                
                return analytics
                
        except Exception as e:
            logger.error(f"Failed to get user analytics: {e}")
            return {'user_id': user_id, 'error': str(e)}
    
    async def get_global_analytics(self, days: int = 30) -> Dict[str, Any]:
        """Get global analytics for ML model performance"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        query = """
            SELECT 
                COUNT(DISTINCT up.user_id) as active_users,
                COUNT(rf.recommendation_id) as total_feedback,
                AVG(CASE WHEN rf.rating IS NOT NULL THEN rf.rating ELSE NULL END) as avg_rating,
                COUNT(CASE WHEN rf.feedback_type = 'like' THEN 1 END) as total_likes,
                COUNT(CASE WHEN rf.feedback_type = 'dislike' THEN 1 END) as total_dislikes,
                COUNT(CASE WHEN rf.feedback_type = 'book' THEN 1 END) as total_bookings,
                COUNT(i.itinerary_id) as total_itineraries,
                COUNT(CASE WHEN i.status = 'booked' THEN 1 END) as booked_itineraries
            FROM recommendations.user_preferences up
            LEFT JOIN recommendations.recommendation_feedback rf ON up.user_id = rf.user_id
                AND rf.created_at >= $1
            LEFT JOIN recommendations.itineraries i ON up.user_id = i.user_id
                AND i.created_at >= $1
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(query, since_date)
                
                analytics = {
                    'period_days': days,
                    'active_users': row['active_users'] or 0,
                    'total_feedback': row['total_feedback'] or 0,
                    'average_rating': float(row['avg_rating']) if row['avg_rating'] else 0.0,
                    'total_likes': row['total_likes'] or 0,
                    'total_dislikes': row['total_dislikes'] or 0,
                    'total_bookings': row['total_bookings'] or 0,
                    'total_itineraries': row['total_itineraries'] or 0,
                    'booked_itineraries': row['booked_itineraries'] or 0,
                    'recommendation_success_rate': 0.0,
                    'booking_conversion_rate': 0.0
                }
                
                # Calculate success rates
                total_feedback = analytics['total_likes'] + analytics['total_dislikes']
                if total_feedback > 0:
                    analytics['recommendation_success_rate'] = analytics['total_likes'] / total_feedback
                
                if analytics['total_itineraries'] > 0:
                    analytics['booking_conversion_rate'] = analytics['booked_itineraries'] / analytics['total_itineraries']
                
                return analytics
                
        except Exception as e:
            logger.error(f"Failed to get global analytics: {e}")
            return {'error': str(e)}
    
    # Model Storage Operations
    
    async def save_model_metadata(
        self,
        model_type: str,
        model_version: str,
        performance_metrics: Dict[str, float],
        training_data_info: Dict[str, Any]
    ) -> bool:
        """Save ML model metadata"""
        query = """
            INSERT INTO recommendations.model_metadata 
            (model_type, model_version, performance_metrics, training_data_info, created_at)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (model_type, model_version)
            DO UPDATE SET 
                performance_metrics = $3,
                training_data_info = $4,
                updated_at = $5
        """
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    query,
                    model_type,
                    model_version,
                    json.dumps(performance_metrics),
                    json.dumps(training_data_info),
                    datetime.utcnow()
                )
            return True
            
        except Exception as e:
            logger.error(f"Failed to save model metadata: {e}")
            return False
    
    async def get_model_metadata(self, model_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get ML model metadata"""
        if model_type:
            query = """
                SELECT * FROM recommendations.model_metadata 
                WHERE model_type = $1
                ORDER BY created_at DESC
            """
            params = [model_type]
        else:
            query = """
                SELECT * FROM recommendations.model_metadata 
                ORDER BY model_type, created_at DESC
            """
            params = []
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(query, *params)
                
                models = []
                for row in rows:
                    models.append({
                        'model_type': row['model_type'],
                        'model_version': row['model_version'],
                        'performance_metrics': json.loads(row['performance_metrics']),
                        'training_data_info': json.loads(row['training_data_info']),
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return models
                
        except Exception as e:
            logger.error(f"Failed to get model metadata: {e}")
            return []
    
    # Utility Methods
    
    async def cleanup_old_data(self, days_to_keep: int = 365) -> bool:
        """Clean up old recommendation data"""
        cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
        
        cleanup_queries = [
            "DELETE FROM recommendations.recommendation_feedback WHERE created_at < $1",
            "DELETE FROM recommendations.itineraries WHERE created_at < $1 AND status != 'booked'"
        ]
        
        try:
            async with self.pool.acquire() as conn:
                for query in cleanup_queries:
                    await conn.execute(query, cutoff_date)
            
            logger.info(f"Cleaned up recommendation data older than {days_to_keep} days")
            return True
            
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")
            return False
    
    async def health_check(self) -> Dict[str, Any]:
        """Check repository health"""
        try:
            async with self.pool.acquire() as conn:
                # Test connection with simple query
                await conn.fetchval("SELECT 1")
                
                # Get basic statistics
                stats_query = """
                    SELECT 
                        (SELECT COUNT(*) FROM recommendations.user_preferences) as total_users,
                        (SELECT COUNT(*) FROM recommendations.recommendation_feedback) as total_feedback,
                        (SELECT COUNT(*) FROM recommendations.itineraries) as total_itineraries
                """
                
                stats = await conn.fetchrow(stats_query)
                
                return {
                    'status': 'healthy',
                    'database_connected': True,
                    'total_users': stats['total_users'],
                    'total_feedback': stats['total_feedback'],
                    'total_itineraries': stats['total_itineraries'],
                    'timestamp': datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            return {
                'status': 'unhealthy',
                'database_connected': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }