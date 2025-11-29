# VoyageCraft API Keys Setup Guide

This guide will help you obtain all the necessary API keys for the VoyageCraft travel platform. Each service requires specific API keys for full functionality.

## 🔑 Required API Keys Overview

| Service | API Key | Purpose | Cost | Setup Time |
|---------|---------|---------|------|------------|
| OpenWeather | API Key | Weather data for destinations | Free tier available | 5 minutes |
| Google Maps | API Key | Maps, geocoding, places | $200 monthly credit | 10 minutes |
| OpenAI | API Key | AI recommendations, chat | Pay-per-use | 5 minutes |
| SendGrid | API Key | Email notifications | Free tier 100/day | 10 minutes |
| Twilio | Auth Token & SID | SMS notifications | Pay-per-use | 10 minutes |
| Firebase | Service Account | Push notifications | Free tier available | 15 minutes |
| Unsplash | Access Key | Destination photos | Free tier 50/hour | 5 minutes |

## 📋 Detailed Setup Instructions

### 1. OpenWeather API (Weather Data)

**Purpose:** Get current weather and forecasts for destinations

**Steps:**
1. Go to [OpenWeatherMap](https://openweathermap.org/api)
2. Click "Sign Up" (free account)
3. Verify your email
4. Go to "API Keys" section
5. Copy your default API key

**Environment Variable:**
```bash
OPENWEATHER_API_KEY=your_api_key_here
```

**Cost:** Free tier includes 1,000 calls/day

---

### 2. Google Maps Platform APIs

**Purpose:** Maps, geocoding, places search, directions

**Required APIs:**
- Maps JavaScript API
- Geocoding API
- Places API
- Directions API

**Steps:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable billing (required for Maps APIs)
4. Navigate to "APIs & Services" > "Library"
5. Enable these APIs:
   - Maps JavaScript API
   - Geocoding API
   - Places API
   - Directions API
6. Go to "Credentials" > "Create Credentials" > "API Key"
7. Restrict the API key to your required APIs

**Environment Variable:**
```bash
GOOGLE_MAPS_API_KEY=your_api_key_here
```

**Cost:** $200 monthly credit, then pay-per-use

---

### 3. OpenAI API (AI Recommendations)

**Purpose:** AI-powered travel recommendations and itinerary generation

**Steps:**
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up for an account
3. Add billing information (required for API access)
4. Go to "API Keys" section
5. Click "Create new secret key"
6. Copy and store the key securely

**Environment Variable:**
```bash
OPENAI_API_KEY=your_api_key_here
```

**Cost:** Pay-per-token usage (GPT-3.5-turbo: ~$0.002/1K tokens)

---

### 4. SendGrid (Email Notifications)

**Purpose:** Send transactional emails (booking confirmations, notifications)

**Steps:**
1. Go to [SendGrid](https://sendgrid.com/)
2. Sign up for free account
3. Verify your email and account
4. Go to "Settings" > "API Keys"
5. Click "Create API Key"
6. Choose "Full Access" for simplicity
7. Copy the API key

**Environment Variable:**
```bash
SENDGRID_API_KEY=your_api_key_here
SENDGRID_FROM_EMAIL=your_verified_sender@email.com
```

**Cost:** Free tier includes 100 emails/day

---

### 5. Twilio (SMS Notifications)

**Purpose:** Send SMS notifications for bookings and alerts

**Steps:**
1. Go to [Twilio](https://www.twilio.com/)
2. Sign up for account (free trial includes $15 credit)
3. Verify your phone number
4. Go to Console Dashboard
5. Find your Account SID and Auth Token
6. Get a Twilio phone number

**Environment Variables:**
```bash
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_twilio_number
```

**Cost:** Pay-per-SMS (~$0.0075 per SMS in US)

---

### 6. Firebase (Push Notifications)

**Purpose:** Send push notifications to mobile/web apps

**Steps:**
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project
3. Add a web app to your project
4. Go to Project Settings > Service Accounts
5. Generate new private key
6. Download the JSON file
7. Enable Cloud Messaging API

**Environment Variables:**
```bash
FIREBASE_SERVICE_ACCOUNT_PATH=/path/to/service-account.json
FIREBASE_PROJECT_ID=your_project_id
```

**Cost:** Free tier includes 200,000 messages/month

---

### 7. Unsplash (Destination Photos)

**Purpose:** High-quality photos for destinations and activities

**Steps:**
1. Go to [Unsplash Developers](https://unsplash.com/developers)
2. Create account and log in
3. Click "New Application"
4. Fill out application details
5. Accept terms and create app
6. Copy your Access Key

**Environment Variable:**
```bash
UNSPLASH_ACCESS_KEY=your_access_key
```

**Cost:** Free tier includes 50 requests/hour

---

## 🔧 Environment Configuration

Create a `.env` file in your project root with all the API keys:

```bash
# Weather Service
OPENWEATHER_API_KEY=your_openweather_key

# Google Services  
GOOGLE_MAPS_API_KEY=your_google_maps_key

# AI Services
OPENAI_API_KEY=your_openai_key

# Email Service
SENDGRID_API_KEY=your_sendgrid_key
SENDGRID_FROM_EMAIL=noreply@yourapp.com

# SMS Service
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=+1234567890

# Push Notifications
FIREBASE_SERVICE_ACCOUNT_PATH=./config/firebase-service-account.json
FIREBASE_PROJECT_ID=your_firebase_project

# Photo Service
UNSPLASH_ACCESS_KEY=your_unsplash_key

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/voyagecraft
REDIS_URL=redis://localhost:6379

# JWT
JWT_SECRET_KEY=your_super_secure_jwt_secret_key_here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application
DEBUG=True
ENVIRONMENT=development
```

## 🚀 Quick Start Setup Script

I'll create a setup script that checks all your API keys:

```python
# test_api_keys.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_openweather():
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        return False, "API key not found"
    
    url = f"http://api.openweathermap.org/data/2.5/weather?q=London&appid={api_key}"
    response = requests.get(url)
    return response.status_code == 200, response.status_code

def test_google_maps():
    api_key = os.getenv('GOOGLE_MAPS_API_KEY')
    if not api_key:
        return False, "API key not found"
    
    url = f"https://maps.googleapis.com/maps/api/geocode/json?address=London&key={api_key}"
    response = requests.get(url)
    return response.status_code == 200, response.status_code

# Add more test functions for other APIs...

if __name__ == "__main__":
    print("🔑 Testing API Keys...")
    
    tests = [
        ("OpenWeather", test_openweather),
        ("Google Maps", test_google_maps),
    ]
    
    for name, test_func in tests:
        success, result = test_func()
        status = "✅" if success else "❌"
        print(f"{status} {name}: {result}")
```

## 💡 Pro Tips

1. **API Key Security:**
   - Never commit API keys to version control
   - Use environment variables or secure vaults
   - Implement key rotation policies

2. **Cost Management:**
   - Set up billing alerts for paid APIs
   - Implement caching to reduce API calls
   - Use free tiers for development

3. **Rate Limiting:**
   - Implement retry logic with exponential backoff
   - Cache responses when possible
   - Monitor usage dashboards

4. **Testing:**
   - Use sandbox/test endpoints when available
   - Create separate keys for development/production
   - Test all integrations before deploying

## 🔄 Next Steps

Once you have all API keys configured:

1. Update your `.env` file with all keys
2. Run the API key test script
3. Start the backend services
4. Test the frontend integration
5. Deploy to production with secure key management

## 📞 Support

If you encounter issues with any API setup:

- OpenWeather: [Documentation](https://openweathermap.org/api)
- Google Maps: [Documentation](https://developers.google.com/maps/documentation)
- OpenAI: [Documentation](https://platform.openai.com/docs)
- SendGrid: [Documentation](https://docs.sendgrid.com/)
- Twilio: [Documentation](https://www.twilio.com/docs)
- Firebase: [Documentation](https://firebase.google.com/docs)
- Unsplash: [Documentation](https://unsplash.com/documentation)

Remember to keep your API keys secure and never share them publicly!