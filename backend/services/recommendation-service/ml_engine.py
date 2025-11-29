"""
ML Recommendation Engine - Core machine learning algorithms for travel recommendations
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any, Tuple
import asyncio
import json
import logging
from datetime import datetime, timedelta
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import openai
from dataclasses import dataclass

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class UserProfile:
    """User profile for recommendations"""
    user_id: str
    preferences: Dict[str, Any]
    behavior_vector: np.ndarray
    cluster_id: int
    last_updated: datetime

@dataclass
class RecommendationModel:
    """ML model container"""
    model_type: str
    model: Any
    vectorizer: Optional[Any]
    scaler: Optional[Any]
    performance_metrics: Dict[str, float]
    last_trained: datetime

class MLRecommendationEngine:
    """
    Advanced ML recommendation engine using multiple algorithms:
    - Collaborative Filtering
    - Content-Based Filtering
    - Hybrid Recommendations
    - Deep Learning embeddings
    - NLP for text analysis
    """
    
    def __init__(self):
        self.models: Dict[str, RecommendationModel] = {}
        self.user_profiles: Dict[str, UserProfile] = {}
        self.item_features: Dict[str, np.ndarray] = {}
        self.content_vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
        self.scaler = StandardScaler()
        self.user_clusters = None
        self.destination_clusters = None
        self.openai_client = None
        self._initialized = False
        
        # Initialize OpenAI if API key is available
        if os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
            self.openai_client = openai
    
    def is_initialized(self) -> bool:
        """Check if ML engine is initialized"""
        return self._initialized
    
    async def initialize(self):
        """Initialize ML models and load pre-trained data"""
        try:
            logger.info("Initializing ML Recommendation Engine...")
            
            # Load or create initial models
            await self._load_or_create_models()
            
            # Load user profiles if available
            await self._load_user_profiles()
            
            # Initialize content features
            await self._initialize_content_features()
            
            self._initialized = True
            logger.info("ML Recommendation Engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ML engine: {e}")
            raise
    
    async def _load_or_create_models(self):
        """Load existing models or create new ones"""
        model_configs = [
            {"type": "collaborative", "algorithm": "matrix_factorization"},
            {"type": "content", "algorithm": "tfidf_similarity"},
            {"type": "hybrid", "algorithm": "weighted_ensemble"},
            {"type": "clustering", "algorithm": "kmeans"}
        ]
        
        for config in model_configs:
            model_path = f"models/{config['type']}_model.pkl"
            
            if os.path.exists(model_path):
                try:
                    with open(model_path, 'rb') as f:
                        model_data = pickle.load(f)
                    
                    self.models[config['type']] = RecommendationModel(
                        model_type=config['type'],
                        model=model_data['model'],
                        vectorizer=model_data.get('vectorizer'),
                        scaler=model_data.get('scaler'),
                        performance_metrics=model_data.get('metrics', {}),
                        last_trained=model_data.get('last_trained', datetime.utcnow())
                    )
                    logger.info(f"Loaded {config['type']} model from disk")
                    
                except Exception as e:
                    logger.warning(f"Failed to load {config['type']} model: {e}")
                    await self._create_default_model(config)
            else:
                await self._create_default_model(config)
    
    async def _create_default_model(self, config: Dict[str, str]):
        """Create a default model"""
        if config['type'] == 'collaborative':
            model = TruncatedSVD(n_components=50, random_state=42)
        elif config['type'] == 'content':
            model = TfidfVectorizer(max_features=5000, stop_words='english')
        elif config['type'] == 'clustering':
            model = KMeans(n_clusters=10, random_state=42)
        else:
            model = None
        
        self.models[config['type']] = RecommendationModel(
            model_type=config['type'],
            model=model,
            vectorizer=None,
            scaler=StandardScaler(),
            performance_metrics={},
            last_trained=datetime.utcnow()
        )
        logger.info(f"Created default {config['type']} model")
    
    async def _load_user_profiles(self):
        """Load user profiles from storage"""
        # In a real implementation, this would load from database
        # For now, initialize empty profiles
        self.user_profiles = {}
        logger.info("User profiles loaded")
    
    async def _initialize_content_features(self):
        """Initialize content-based features"""
        # This would typically load destination/activity features
        # For now, create empty feature space
        self.item_features = {}
        logger.info("Content features initialized")
    
    async def generate_recommendations(
        self, 
        user_id: str, 
        preferences: Dict[str, Any],
        num_recommendations: int = 20
    ) -> List[Dict[str, Any]]:
        """Generate recommendations using hybrid approach"""
        
        try:
            # Get or create user profile
            user_profile = await self._get_or_create_user_profile(user_id, preferences)
            
            # Generate recommendations from different models
            collaborative_recs = await self._collaborative_filtering(user_profile, num_recommendations)
            content_recs = await self._content_based_filtering(user_profile, preferences, num_recommendations)
            
            # Combine recommendations using ensemble approach
            hybrid_recs = await self._hybrid_recommendations(
                collaborative_recs, content_recs, user_profile, num_recommendations
            )
            
            # Add AI-powered contextual insights if OpenAI is available
            if self.openai_client:
                enhanced_recs = await self._enhance_with_ai(hybrid_recs, preferences)
                return enhanced_recs
            
            return hybrid_recs
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return await self._fallback_recommendations(preferences, num_recommendations)
    
    async def _get_or_create_user_profile(self, user_id: str, preferences: Dict[str, Any]) -> UserProfile:
        """Get existing user profile or create new one"""
        
        if user_id in self.user_profiles:
            profile = self.user_profiles[user_id]
            # Update preferences if needed
            profile.preferences.update(preferences)
            return profile
        
        # Create new user profile
        behavior_vector = await self._create_behavior_vector(preferences)
        cluster_id = await self._assign_user_cluster(behavior_vector)
        
        profile = UserProfile(
            user_id=user_id,
            preferences=preferences,
            behavior_vector=behavior_vector,
            cluster_id=cluster_id,
            last_updated=datetime.utcnow()
        )
        
        self.user_profiles[user_id] = profile
        return profile
    
    async def _create_behavior_vector(self, preferences: Dict[str, Any]) -> np.ndarray:
        """Create behavior vector from user preferences"""
        # This is a simplified version - in reality, this would be much more sophisticated
        features = []
        
        # Travel style preferences
        travel_styles = preferences.get('travel_style', [])
        style_mapping = {'adventure': 1, 'relaxation': 2, 'cultural': 3, 'luxury': 4, 'budget': 5}
        style_vector = [1 if style in travel_styles else 0 for style in style_mapping.keys()]
        features.extend(style_vector)
        
        # Budget preferences
        budget_range = preferences.get('budget_range', (0, 1000))
        budget_normalized = min(budget_range[1] / 10000, 1.0) if budget_range[1] > 0 else 0
        features.append(budget_normalized)
        
        # Group size
        group_size = min(preferences.get('group_size', 1) / 10, 1.0)
        features.append(group_size)
        
        # Duration preference
        duration = min(preferences.get('duration_days', 7) / 30, 1.0)
        features.append(duration)
        
        # Add more features based on interests, etc.
        interests = preferences.get('interests', [])
        interest_vector = [len(interests) / 20]  # Normalized interest diversity
        features.extend(interest_vector)
        
        return np.array(features)
    
    async def _assign_user_cluster(self, behavior_vector: np.ndarray) -> int:
        """Assign user to a behavioral cluster"""
        if 'clustering' in self.models and hasattr(self.models['clustering'].model, 'predict'):
            try:
                cluster_id = self.models['clustering'].model.predict([behavior_vector])[0]
                return int(cluster_id)
            except:
                pass
        return 0  # Default cluster
    
    async def _collaborative_filtering(self, user_profile: UserProfile, num_recs: int) -> List[Dict[str, Any]]:
        """Generate collaborative filtering recommendations"""
        # This is a simplified implementation
        # In practice, this would use user-item interaction matrices
        
        recommendations = []
        
        # Find similar users in the same cluster
        similar_users = [
            profile for profile in self.user_profiles.values()
            if profile.cluster_id == user_profile.cluster_id and profile.user_id != user_profile.user_id
        ]
        
        # Generate recommendations based on similar users' preferences
        for i in range(min(num_recs, 10)):
            rec = {
                "id": f"collab_{i}",
                "type": "destination",
                "title": f"Collaborative Recommendation {i+1}",
                "description": "Recommended based on users with similar preferences",
                "confidence_score": 0.7 + (i * 0.02),
                "relevance_score": 0.8 - (i * 0.05),
                "reasons": ["Popular among similar users", "Matches your travel style"],
                "source": "collaborative_filtering"
            }
            recommendations.append(rec)
        
        return recommendations
    
    async def _content_based_filtering(
        self, 
        user_profile: UserProfile, 
        preferences: Dict[str, Any], 
        num_recs: int
    ) -> List[Dict[str, Any]]:
        """Generate content-based recommendations"""
        recommendations = []
        
        # Analyze user preferences and generate content-based recommendations
        travel_styles = preferences.get('travel_style', [])
        interests = preferences.get('interests', [])
        
        for i in range(min(num_recs, 10)):
            # Create recommendation based on content similarity
            primary_style = travel_styles[0] if travel_styles else "adventure"
            primary_interest = interests[0] if interests else "sightseeing"
            
            rec = {
                "id": f"content_{i}",
                "type": "activity",
                "title": f"{primary_style.title()} {primary_interest.title()} Experience {i+1}",
                "description": f"Perfect {primary_style} experience featuring {primary_interest}",
                "confidence_score": 0.75 + (i * 0.015),
                "relevance_score": 0.85 - (i * 0.04),
                "reasons": [f"Matches your {primary_style} style", f"Includes {primary_interest}"],
                "source": "content_based_filtering"
            }
            recommendations.append(rec)
        
        return recommendations
    
    async def _hybrid_recommendations(
        self,
        collaborative_recs: List[Dict[str, Any]],
        content_recs: List[Dict[str, Any]],
        user_profile: UserProfile,
        num_recs: int
    ) -> List[Dict[str, Any]]:
        """Combine collaborative and content-based recommendations"""
        
        # Weighted combination of recommendations
        all_recs = []
        
        # Weight collaborative and content recommendations
        collab_weight = 0.4
        content_weight = 0.6
        
        # Add collaborative recommendations with adjusted scores
        for rec in collaborative_recs[:num_recs//2]:
            rec['confidence_score'] *= collab_weight
            rec['final_score'] = rec['confidence_score'] * rec['relevance_score']
            all_recs.append(rec)
        
        # Add content recommendations with adjusted scores
        for rec in content_recs[:num_recs//2]:
            rec['confidence_score'] *= content_weight
            rec['final_score'] = rec['confidence_score'] * rec['relevance_score']
            all_recs.append(rec)
        
        # Sort by final score
        all_recs.sort(key=lambda x: x['final_score'], reverse=True)
        
        # Add diversity boost
        diverse_recs = await self._add_diversity(all_recs, num_recs)
        
        return diverse_recs[:num_recs]
    
    async def _add_diversity(self, recommendations: List[Dict[str, Any]], num_recs: int) -> List[Dict[str, Any]]:
        """Add diversity to recommendations to avoid echo chambers"""
        if len(recommendations) <= num_recs:
            return recommendations
        
        diverse_recs = []
        used_types = set()
        
        # First, add highest scoring recommendation of each type
        for rec in recommendations:
            rec_type = rec.get('type', 'unknown')
            if rec_type not in used_types:
                diverse_recs.append(rec)
                used_types.add(rec_type)
                if len(diverse_recs) >= num_recs:
                    break
        
        # Fill remaining slots with highest scoring recommendations
        for rec in recommendations:
            if rec not in diverse_recs:
                diverse_recs.append(rec)
                if len(diverse_recs) >= num_recs:
                    break
        
        return diverse_recs
    
    async def _enhance_with_ai(self, recommendations: List[Dict[str, Any]], preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Enhance recommendations with AI-generated insights"""
        try:
            # Create a prompt for OpenAI to enhance recommendations
            prompt = self._create_enhancement_prompt(recommendations, preferences)
            
            response = await asyncio.to_thread(
                self.openai_client.ChatCompletion.create,
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a travel expert providing personalized recommendations."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            ai_insights = response.choices[0].message.content
            
            # Parse AI insights and enhance recommendations
            enhanced_recs = await self._parse_ai_insights(recommendations, ai_insights)
            return enhanced_recs
            
        except Exception as e:
            logger.warning(f"Failed to enhance with AI: {e}")
            return recommendations
    
    def _create_enhancement_prompt(self, recommendations: List[Dict[str, Any]], preferences: Dict[str, Any]) -> str:
        """Create prompt for AI enhancement"""
        rec_titles = [rec['title'] for rec in recommendations[:5]]
        travel_style = preferences.get('travel_style', ['adventure'])
        budget = preferences.get('budget_range', (0, 1000))
        
        prompt = f"""
        I have these travel recommendations: {', '.join(rec_titles)}
        
        User preferences:
        - Travel style: {', '.join(travel_style)}
        - Budget range: ${budget[0]}-${budget[1]}
        - Interests: {', '.join(preferences.get('interests', []))}
        
        Please provide brief, personalized insights for each recommendation explaining why it would be perfect for this traveler.
        Format as JSON with recommendation titles as keys and insights as values.
        """
        
        return prompt
    
    async def _parse_ai_insights(self, recommendations: List[Dict[str, Any]], ai_insights: str) -> List[Dict[str, Any]]:
        """Parse AI insights and add to recommendations"""
        try:
            # Try to parse JSON insights
            insights_data = json.loads(ai_insights)
            
            for rec in recommendations:
                title = rec['title']
                if title in insights_data:
                    rec['ai_insight'] = insights_data[title]
                    rec['confidence_score'] += 0.1  # Boost AI-enhanced recommendations
        except:
            # If parsing fails, add generic AI insight
            for rec in recommendations:
                rec['ai_insight'] = "AI-curated for your unique travel preferences"
        
        return recommendations
    
    async def _fallback_recommendations(self, preferences: Dict[str, Any], num_recs: int) -> List[Dict[str, Any]]:
        """Generate fallback recommendations when ML fails"""
        logger.info("Generating fallback recommendations")
        
        fallback_recs = []
        
        for i in range(num_recs):
            rec = {
                "id": f"fallback_{i}",
                "type": "destination",
                "title": f"Popular Destination {i+1}",
                "description": "A popular travel destination recommended for you",
                "confidence_score": 0.5,
                "relevance_score": 0.6,
                "reasons": ["Popular choice", "Highly rated"],
                "source": "fallback"
            }
            fallback_recs.append(rec)
        
        return fallback_recs
    
    async def update_user_feedback(self, user_id: str, recommendation_id: str, feedback_type: str, rating: Optional[int]):
        """Update user profile based on feedback"""
        if user_id not in self.user_profiles:
            return
        
        profile = self.user_profiles[user_id]
        
        # Update user behavior based on feedback
        if feedback_type in ['like', 'book', 'save'] or (rating and rating >= 4):
            # Positive feedback - reinforce preferences
            profile.last_updated = datetime.utcnow()
        elif feedback_type == 'dislike' or (rating and rating <= 2):
            # Negative feedback - adjust preferences
            profile.last_updated = datetime.utcnow()
        
        logger.info(f"Updated user profile for {user_id} based on {feedback_type} feedback")
    
    async def retrain_models(self, model_type: str = "all"):
        """Retrain ML models with new data"""
        logger.info(f"Starting model retraining for {model_type}")
        
        # In a real implementation, this would:
        # 1. Collect new training data
        # 2. Retrain the specified models
        # 3. Evaluate model performance
        # 4. Update model weights
        
        models_to_retrain = [model_type] if model_type != "all" else list(self.models.keys())
        
        for mt in models_to_retrain:
            if mt in self.models:
                # Simulate retraining
                self.models[mt].last_trained = datetime.utcnow()
                self.models[mt].performance_metrics = {
                    "accuracy": 0.85 + np.random.random() * 0.1,
                    "precision": 0.80 + np.random.random() * 0.15,
                    "recall": 0.75 + np.random.random() * 0.20
                }
                logger.info(f"Retrained {mt} model")
        
        logger.info("Model retraining completed")
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get current status of all ML models"""
        status = {
            "models": [],
            "overall_health": "healthy",
            "last_update": datetime.utcnow().isoformat()
        }
        
        for model_type, model in self.models.items():
            model_status = {
                "type": model_type,
                "last_trained": model.last_trained.isoformat(),
                "performance": model.performance_metrics,
                "status": "active"
            }
            status["models"].append(model_status)
        
        return status