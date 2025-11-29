#!/usr/bin/env python3
"""
VoyageCraft API Keys Test Script

This script tests all required API keys to ensure they're properly configured
and working before starting the application.
"""

import os
import sys
import json
import requests
from typing import Dict, Tuple, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class APIKeyTester:
    def __init__(self):
        self.results = {}
        self.all_passed = True

    def test_openweather(self) -> Tuple[bool, str]:
        """Test OpenWeather API key"""
        api_key = os.getenv('OPENWEATHER_API_KEY')
        if not api_key:
            return False, "❌ API key not found in environment"
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': 'London',
                'appid': api_key,
                'units': 'metric'
            }
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                temp = data['main']['temp']
                return True, f"✅ Working! Current temp in London: {temp}°C"
            elif response.status_code == 401:
                return False, "❌ Invalid API key"
            else:
                return False, f"❌ HTTP {response.status_code}: {response.text}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_google_maps(self) -> Tuple[bool, str]:
        """Test Google Maps API key"""
        api_key = os.getenv('GOOGLE_MAPS_API_KEY')
        if not api_key:
            return False, "❌ API key not found in environment"
        
        try:
            url = "https://maps.googleapis.com/maps/api/geocode/json"
            params = {
                'address': 'London, UK',
                'key': api_key
            }
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'OK':
                    location = data['results'][0]['geometry']['location']
                    return True, f"✅ Working! London coordinates: {location['lat']}, {location['lng']}"
                else:
                    return False, f"❌ API Error: {data['status']}"
            else:
                return False, f"❌ HTTP {response.status_code}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_openai(self) -> Tuple[bool, str]:
        """Test OpenAI API key"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            return False, "❌ API key not found in environment"
        
        try:
            url = "https://api.openai.com/v1/models"
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                model_count = len(data['data'])
                return True, f"✅ Working! Access to {model_count} models"
            elif response.status_code == 401:
                return False, "❌ Invalid API key"
            else:
                return False, f"❌ HTTP {response.status_code}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_sendgrid(self) -> Tuple[bool, str]:
        """Test SendGrid API key"""
        api_key = os.getenv('SENDGRID_API_KEY')
        if not api_key:
            return False, "❌ API key not found in environment"
        
        try:
            url = "https://api.sendgrid.com/v3/user/profile"
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                username = data.get('username', 'Unknown')
                return True, f"✅ Working! Authenticated as: {username}"
            elif response.status_code == 401:
                return False, "❌ Invalid API key"
            else:
                return False, f"❌ HTTP {response.status_code}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_twilio(self) -> Tuple[bool, str]:
        """Test Twilio credentials"""
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        
        if not account_sid or not auth_token:
            return False, "❌ Credentials not found in environment"
        
        try:
            from twilio.rest import Client
            client = Client(account_sid, auth_token)
            
            # Test by fetching account info
            account = client.api.accounts(account_sid).fetch()
            return True, f"✅ Working! Account status: {account.status}"
            
        except ImportError:
            return False, "❌ Twilio library not installed (pip install twilio)"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_unsplash(self) -> Tuple[bool, str]:
        """Test Unsplash API key"""
        access_key = os.getenv('UNSPLASH_ACCESS_KEY')
        if not access_key:
            return False, "❌ Access key not found in environment"
        
        try:
            url = "https://api.unsplash.com/photos"
            headers = {
                'Authorization': f'Client-ID {access_key}'
            }
            params = {
                'query': 'travel',
                'per_page': 1
            }
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    return True, f"✅ Working! Found {len(data)} photos"
                else:
                    return True, "✅ Working! (No photos returned)"
            elif response.status_code == 401:
                return False, "❌ Invalid access key"
            else:
                return False, f"❌ HTTP {response.status_code}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_firebase(self) -> Tuple[bool, str]:
        """Test Firebase service account"""
        service_account_path = os.getenv('FIREBASE_SERVICE_ACCOUNT_PATH')
        project_id = os.getenv('FIREBASE_PROJECT_ID')
        
        if not service_account_path:
            return False, "❌ Service account path not found in environment"
        
        if not project_id:
            return False, "❌ Project ID not found in environment"
        
        if not os.path.exists(service_account_path):
            return False, f"❌ Service account file not found: {service_account_path}"
        
        try:
            with open(service_account_path, 'r') as f:
                service_account = json.load(f)
            
            if service_account.get('project_id') == project_id:
                return True, f"✅ Working! Project: {project_id}"
            else:
                return False, "❌ Project ID mismatch in service account"
                
        except Exception as e:
            return False, f"❌ Error reading service account: {str(e)}"

    def test_database(self) -> Tuple[bool, str]:
        """Test database connection"""
        database_url = os.getenv('DATABASE_URL')
        if not database_url:
            return False, "❌ Database URL not found in environment"
        
        try:
            import psycopg2
            from urllib.parse import urlparse
            
            parsed = urlparse(database_url)
            conn = psycopg2.connect(
                host=parsed.hostname,
                port=parsed.port,
                database=parsed.path[1:],
                user=parsed.username,
                password=parsed.password
            )
            conn.close()
            return True, "✅ Working! Database connection successful"
            
        except ImportError:
            return False, "❌ psycopg2 not installed (pip install psycopg2-binary)"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def test_redis(self) -> Tuple[bool, str]:
        """Test Redis connection"""
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        
        try:
            import redis
            r = redis.from_url(redis_url)
            r.ping()
            return True, "✅ Working! Redis connection successful"
            
        except ImportError:
            return False, "❌ redis library not installed (pip install redis)"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def run_all_tests(self):
        """Run all API key tests"""
        print("🔑 VoyageCraft API Keys Test")
        print("=" * 50)
        
        tests = [
            ("OpenWeather API", self.test_openweather),
            ("Google Maps API", self.test_google_maps),
            ("OpenAI API", self.test_openai),
            ("SendGrid API", self.test_sendgrid),
            ("Twilio API", self.test_twilio),
            ("Unsplash API", self.test_unsplash),
            ("Firebase Config", self.test_firebase),
            ("PostgreSQL Database", self.test_database),
            ("Redis Cache", self.test_redis),
        ]
        
        for name, test_func in tests:
            print(f"\n🧪 Testing {name}...")
            success, message = test_func()
            print(f"   {message}")
            
            self.results[name] = {
                'success': success,
                'message': message
            }
            
            if not success:
                self.all_passed = False
        
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 50)
        print("📊 Test Summary")
        print("=" * 50)
        
        passed = sum(1 for r in self.results.values() if r['success'])
        total = len(self.results)
        
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {total - passed}/{total}")
        
        if self.all_passed:
            print("\n🎉 All tests passed! Your VoyageCraft setup is ready!")
            print("\nNext steps:")
            print("1. Start your backend services")
            print("2. Start your frontend application")
            print("3. Test the full application flow")
        else:
            print("\n⚠️  Some tests failed. Please check the configuration above.")
            print("\nFailed services:")
            for name, result in self.results.items():
                if not result['success']:
                    print(f"   - {name}: {result['message']}")
            
            print("\n📖 Refer to docs/API_KEYS_SETUP.md for detailed setup instructions")
        
        return self.all_passed

def main():
    """Main function"""
    print("🚀 Starting VoyageCraft API Configuration Test...\n")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("⚠️  .env file not found!")
        print("Please create a .env file with your API keys.")
        print("Refer to .env.example for the required format.")
        sys.exit(1)
    
    tester = APIKeyTester()
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()