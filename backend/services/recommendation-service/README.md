# VoyageCraft AI Recommendation Service

Advanced machine learning-powered recommendation engine for personalized travel suggestions and itinerary generation.

## 🧠 Features

### Core AI Capabilities
- **Hybrid ML Recommendations**: Combines collaborative filtering, content-based filtering, and deep learning
- **Personalized Itineraries**: AI-generated complete travel itineraries with day-by-day planning
- **Behavioral Learning**: Learns from user interactions to improve recommendations over time
- **Real-time Enrichment**: Integrates weather, pricing, and availability data
- **NLP-powered Search**: Natural language destination exploration

### ML Models
- **Collaborative Filtering**: Matrix factorization using TruncatedSVD
- **Content-based Filtering**: TF-IDF vectorization with cosine similarity
- **User Clustering**: K-means clustering for behavioral segmentation
- **Ensemble Methods**: Weighted hybrid recommendations
- **OpenAI Integration**: Enhanced insights with GPT models (optional)

### API Endpoints

#### Recommendations
- `POST /recommendations/generate` - Generate personalized recommendations
- `POST /recommendations/feedback` - Submit feedback for ML training
- `GET /recommendations/trending` - Get trending destinations

#### Itinerary Generation
- `POST /itinerary/generate` - Generate complete travel itinerary
- `GET /itinerary/user/{user_id}` - Get user's saved itineraries

#### Personalization
- `POST /personalization/preferences` - Update user preferences
- `GET /personalization/profile/{user_id}` - Get user profile

#### Analytics & Insights
- `GET /analytics/user-insights` - Get user behavior analytics
- `GET /analytics/recommendation-performance` - Get recommendation metrics

#### ML Model Management
- `POST /ml/retrain` - Trigger model retraining
- `GET /ml/model-status` - Get ML model status

#### Discovery
- `POST /discovery/explore` - NLP-powered destination exploration
- `GET /discovery/seasonal` - Get seasonal recommendations

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL with PostGIS extension
- Redis (optional, for caching)
- Conda (recommended for ML dependencies)

### Installation

1. **Create Conda Environment**
```bash
conda create -n voyagecraft-rec python=3.11
conda activate voyagecraft-rec
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Set Environment Variables**
```bash
export DATABASE_URL="postgresql://user:password@localhost/voyagecraft"
export OPENAI_API_KEY="your-openai-key"  # Optional
export OPENWEATHER_API_KEY="your-weather-key"  # Optional
export GOOGLE_MAPS_API_KEY="your-maps-key"  # Optional
export UNSPLASH_API_KEY="your-photos-key"  # Optional
```

4. **Run Database Migrations**
```bash
psql $DATABASE_URL -f migrations/001_initial_tables.sql
```

5. **Start the Service**
```bash
python main.py
```

### Docker Deployment

```bash
# Build image
docker build -t voyagecraft-recommendation .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:password@db/voyagecraft" \
  -e OPENAI_API_KEY="your-key" \
  voyagecraft-recommendation
```

## 📊 Machine Learning Architecture

### Data Flow
```
User Preferences → Behavior Vector → ML Models → Recommendations
     ↓                                              ↓
User Feedback ← ← ← ← Model Training ← ← ← ← Enrichment APIs
```

### Model Pipeline
1. **Data Preprocessing**: Clean and vectorize user preferences
2. **Feature Engineering**: Create behavior vectors and item features
3. **Model Training**: Train collaborative, content-based, and hybrid models
4. **Prediction**: Generate recommendations using ensemble methods
5. **Post-processing**: Apply filters, ranking, and real-time enrichment
6. **Feedback Loop**: Collect user feedback for continuous learning

### Performance Metrics
- **Accuracy**: Overall prediction accuracy
- **Precision**: Relevant recommendations ratio
- **Recall**: Coverage of user interests
- **Diversity**: Variety in recommendation types
- **Engagement**: User interaction rates

## 🔧 Configuration

### ML Model Configuration
```python
# ml_engine.py - Model hyperparameters
COLLABORATIVE_COMPONENTS = 50  # SVD components
CONTENT_MAX_FEATURES = 5000    # TF-IDF features
USER_CLUSTERS = 10             # K-means clusters
ENSEMBLE_WEIGHTS = {
    "collaborative": 0.4,
    "content": 0.6
}
```

### Database Schema
The service uses the `recommendations` schema with tables:
- `user_preferences` - User ML profiles and behavior vectors
- `recommendation_feedback` - Feedback for model training
- `itineraries` - Generated travel itineraries
- `model_metadata` - ML model performance tracking

## 🧪 Testing

Run the test suite:
```bash
python test_service.py
```

Test individual components:
```bash
# Test ML engine
python -c "from ml_engine import MLRecommendationEngine; print('ML Engine OK')"

# Test schemas
python -c "from schemas import RecommendationRequest; print('Schemas OK')"

# Test service
curl http://localhost:8000/health
```

## 📈 Monitoring & Analytics

### Health Checks
- Service health: `GET /health`
- ML model status: `GET /ml/model-status`
- Database connectivity: Automatic in health check

### Performance Monitoring
- Track recommendation success rates
- Monitor model accuracy over time
- Analyze user engagement metrics
- A/B test different algorithms

### Logging
- Structured logging with Python logging module
- ML model training logs
- User interaction tracking
- Error monitoring and alerting

## 🔄 Model Retraining

### Automatic Retraining
- Triggered by user feedback volume
- Scheduled periodic retraining
- Performance degradation detection

### Manual Retraining
```bash
curl -X POST "http://localhost:8000/ml/retrain?model_type=all"
```

### Model Versioning
- Models stored with version metadata
- Performance comparison tracking
- Rollback capabilities for poor-performing models

## 🔐 Security & Privacy

### Authentication
- JWT token-based authentication
- User isolation for recommendations
- Admin-only endpoints for model management

### Data Privacy
- User preference anonymization
- Behavioral data encryption
- GDPR compliance ready

### API Security
- Request rate limiting
- Input validation and sanitization
- SQL injection prevention

## 🚀 Production Deployment

### Scaling Considerations
- Horizontal scaling with multiple instances
- ML model caching for performance
- Database read replicas for analytics
- Redis for session caching

### Performance Optimization
- Async/await throughout the codebase
- Database query optimization
- ML model vectorization
- Response caching strategies

### Monitoring
- Prometheus metrics integration
- Grafana dashboards
- ELK stack for log analysis
- Custom business metrics

## 📚 API Documentation

Complete API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is part of the VoyageCraft platform and follows the same licensing terms.

## 🆘 Support

For issues and questions:
- Check the API documentation
- Review the test suite for examples
- Check service health endpoints
- Submit issues with detailed logs

---

**VoyageCraft AI Recommendation Service** - Powered by advanced machine learning for personalized travel experiences! 🌟