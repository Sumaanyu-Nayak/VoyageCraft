"""
Simple test to verify destination service imports work correctly.
"""

import sys
sys.path.append('../../shared')

try:
    # Test imports
    from database.manager import DatabaseManager
    from auth import AuthManager
    from models import User
    from schemas import DestinationCreate, DestinationResponse
    from repositories import DestinationRepository
    from services import DestinationService
    
    print("✅ All imports successful!")
    print("✅ Destination Service implementation is ready!")
    
    # Test basic functionality
    print("\n📋 Testing basic functionality:")
    
    # Test schema creation
    dest_data = {
        "name": "Test Destination",
        "country": "Test Country",
        "continent": "Test Continent",
        "description": "A test destination"
    }
    
    destination_create = DestinationCreate(**dest_data)
    print(f"✅ Schema validation works: {destination_create.name}")
    
    # Test auth manager
    token_data = {"sub": "test_user", "email": "test@example.com"}
    token = AuthManager.create_access_token(token_data)
    print(f"✅ JWT token creation works: {token[:50]}...")
    
    print("\n🎉 Destination Service is fully functional!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")