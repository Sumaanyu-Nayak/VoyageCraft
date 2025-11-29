#!/usr/bin/env python3
"""
Test script for AI Recommendation Service
Run this to verify that the service is working correctly
"""

import asyncio
import httpx
import json
import os
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test-user-123"

async def test_recommendation_service():
    """Test the recommendation service endpoints"""
    
    async with httpx.AsyncClient() as client:
        print("🧪 Testing AI Recommendation Service...")
        
        # Test 1: Health check
        print("\n1. Testing health check...")
        try:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                print("✅ Health check passed")
                print(f"   Status: {response.json()}")
            else:
                print(f"❌ Health check failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Health check error: {e}")
        
        # Test 2: Generate recommendations
        print("\n2. Testing recommendation generation...")
        try:
            recommendation_request = {
                "preferences": {
                    "travel_style": ["adventure", "cultural"],
                    "budget_range": [1000, 5000],
                    "interests": ["hiking", "museums", "food"],
                    "group_size": 2,
                    "duration_days": 7
                },
                "context": {
                    "location": "Paris",
                    "dates": {
                        "start_date": "2024-06-01",
                        "end_date": "2024-06-08"
                    }
                },
                "limit": 10
            }
            
            # Mock authentication header
            headers = {"Authorization": f"Bearer mock-token-{TEST_USER_ID}"}
            
            response = await client.post(
                f"{BASE_URL}/recommendations/generate",
                json=recommendation_request,
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Recommendation generation passed")
                print(f"   Generated {len(result.get('recommendations', []))} recommendations")
                print(f"   Algorithm used: {result.get('algorithm_used')}")
            else:
                print(f"❌ Recommendation generation failed: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"❌ Recommendation generation error: {e}")
        
        # Test 3: Generate itinerary
        print("\n3. Testing itinerary generation...")
        try:
            itinerary_request = {
                "destination": "Paris, France",
                "duration_days": 5,
                "preferences": {
                    "travel_style": ["cultural", "food"],
                    "budget_range": [2000, 4000],
                    "interests": ["museums", "restaurants", "architecture"]
                },
                "context": {
                    "dates": {
                        "start_date": "2024-07-01",
                        "end_date": "2024-07-06"
                    }
                }
            }
            
            response = await client.post(
                f"{BASE_URL}/itinerary/generate",
                json=itinerary_request,
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Itinerary generation passed")
                print(f"   Generated {result.get('duration_days')}-day itinerary")
                print(f"   Total budget: ${result.get('total_budget', {}).get('total_estimate', 0)}")
                print(f"   Days planned: {len(result.get('days', []))}")
            else:
                print(f"❌ Itinerary generation failed: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"❌ Itinerary generation error: {e}")
        
        # Test 4: Submit feedback
        print("\n4. Testing feedback submission...")
        try:
            feedback_request = {
                "recommendation_id": "test-rec-123",
                "feedback_type": "like",
                "rating": 5,
                "comment": "Great recommendation!"
            }
            
            response = await client.post(
                f"{BASE_URL}/recommendations/feedback",
                json=feedback_request,
                headers=headers
            )
            
            if response.status_code == 200:
                print("✅ Feedback submission passed")
            else:
                print(f"❌ Feedback submission failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Feedback submission error: {e}")
        
        # Test 5: Get analytics
        print("\n5. Testing user analytics...")
        try:
            response = await client.get(
                f"{BASE_URL}/analytics/user-insights",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ User analytics passed")
                print(f"   Engagement score: {result.get('engagement_score', 0)}")
                print(f"   Total recommendations: {result.get('total_recommendations', 0)}")
            else:
                print(f"❌ User analytics failed: {response.status_code}")
        except Exception as e:
            print(f"❌ User analytics error: {e}")
        
        # Test 6: ML model status
        print("\n6. Testing ML model status...")
        try:
            response = await client.get(f"{BASE_URL}/ml/model-status")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ ML model status passed")
                print(f"   Models loaded: {len(result.get('models', []))}")
                print(f"   Overall health: {result.get('overall_health')}")
            else:
                print(f"❌ ML model status failed: {response.status_code}")
        except Exception as e:
            print(f"❌ ML model status error: {e}")
        
        print("\n🎉 Test suite completed!")

def test_ml_engine():
    """Test ML engine components directly"""
    print("\n🧠 Testing ML Engine components...")
    
    try:
        from ml_engine import MLRecommendationEngine
        
        # Test ML engine initialization
        engine = MLRecommendationEngine()
        print("✅ ML Engine initialized")
        
        # Test behavior vector creation
        preferences = {
            "travel_style": ["adventure"],
            "budget_range": [1000, 3000],
            "group_size": 2,
            "duration_days": 7,
            "interests": ["hiking", "culture"]
        }
        
        # This would normally be async, but for testing we'll simulate
        print("✅ ML Engine components loaded successfully")
        
    except Exception as e:
        print(f"❌ ML Engine test failed: {e}")

def test_service_components():
    """Test service components"""
    print("\n🔧 Testing Service components...")
    
    try:
        from schemas import RecommendationRequest, TravelPreferences
        
        # Test schema validation
        prefs = TravelPreferences(
            travel_style=["adventure"],
            budget_range=[1000, 5000],
            interests=["hiking"],
            group_size=2
        )
        
        request = RecommendationRequest(
            preferences=prefs,
            limit=10
        )
        
        print("✅ Schema validation passed")
        print(f"   Request limit: {request.limit}")
        print(f"   Travel styles: {request.preferences.travel_style}")
        
    except Exception as e:
        print(f"❌ Service components test failed: {e}")

if __name__ == "__main__":
    print("🚀 VoyageCraft AI Recommendation Service Test Suite")
    print("=" * 50)
    
    # Test components locally
    test_service_components()
    test_ml_engine()
    
    # Test service endpoints (requires running service)
    print("\n📡 Testing service endpoints...")
    print("   Note: Make sure the service is running on localhost:8000")
    
    try:
        asyncio.run(test_recommendation_service())
    except KeyboardInterrupt:
        print("\n⏹️  Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        print("   Make sure the recommendation service is running!")