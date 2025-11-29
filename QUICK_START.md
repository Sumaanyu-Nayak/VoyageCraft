# VoyageCraft Quick Start Guide

Welcome to VoyageCraft! This guide will help you get the complete AI-powered travel planning application up and running in 15 minutes.

## 🎯 What You're Building

VoyageCraft is a complete travel platform with:
- **AI-powered trip recommendations** using OpenAI
- **Real-time weather data** from OpenWeather
- **Interactive maps** with Google Maps
- **Multi-channel notifications** (Email, SMS, Push)
- **Beautiful destination photos** from Unsplash
- **5 microservices** backend with GraphQL gateway
- **Modern React frontend** with TypeScript

## 🚀 Quick Setup (15 minutes)

### Step 1: Clone and Setup Environment (2 minutes)

```bash
# Navigate to your project
cd /Users/sumaanyu/Programming/Web-Dev-Proj/Js-Proj/VoyageCraft

# Copy environment template
cp .env.example .env

# The project structure is already complete!
```

### Step 2: Get Essential API Keys (8 minutes)

You need **7 API keys** for full functionality. Follow the priority order:

#### 🔴 Critical APIs (Required for core features)

1. **OpenWeather API** (2 min) - Weather data
   - Visit: https://openweathermap.org/api
   - Sign up → Get API key
   - Free: 1,000 calls/day
   - Add to `.env`: `OPENWEATHER_API_KEY=your_key`

2. **Google Maps API** (3 min) - Maps and geocoding
   - Visit: https://console.cloud.google.com/
   - Enable: Maps JavaScript API, Places API, Geocoding API
   - $200 free credit
   - Add to `.env`: `GOOGLE_MAPS_API_KEY=your_key`

3. **OpenAI API** (2 min) - AI recommendations
   - Visit: https://platform.openai.com/
   - $5 free credit
   - Add to `.env`: `OPENAI_API_KEY=your_key`

#### 🟡 Important APIs (Enhanced features)

4. **SendGrid** (1 min) - Email notifications
   - Visit: https://sendgrid.com/
   - Free: 100 emails/day
   - Add to `.env`: `SENDGRID_API_KEY=your_key`

#### 🟢 Optional APIs (Additional features)

5. **Twilio** - SMS notifications
6. **Firebase** - Push notifications  
7. **Unsplash** - High-quality photos

> **Pro Tip**: Start with the first 4 APIs to get core functionality working, then add others later.

### Step 3: Setup Database (2 minutes)

```bash
# Start PostgreSQL and Redis with Docker
docker-compose up -d postgres redis

# Or install locally:
# brew install postgresql redis (macOS)
# sudo apt install postgresql redis-server (Ubuntu)
```

### Step 4: Install Dependencies (2 minutes)

```bash
# Backend dependencies
conda env create -f environment.yml
conda activate voyagecraft

# Frontend dependencies
cd frontend
npm install
cd ..
```

### Step 5: Start the Application (1 minute)

```bash
# Terminal 1: Start backend services
./scripts/start_services.sh

# Terminal 2: Start frontend
cd frontend
npm run dev
```

**🎉 Done!** Visit http://localhost:5173 to see your travel app!

## 🧪 Test Your Setup

Run the API validation script:

```bash
python test_api_keys.py
```

This will test all your API keys and show which services are working.

## 📁 Project Architecture

```
VoyageCraft/
├── services/                    # 5 Microservices
│   ├── user_service/           # Authentication & user management
│   ├── destination_service/    # Places, weather, photos
│   ├── ai_recommendation/      # ML-powered recommendations
│   ├── booking_service/        # Trip planning & bookings
│   └── notification_service/   # Email, SMS, push notifications
├── gateway/                    # GraphQL API gateway
├── frontend/                   # React + TypeScript app
├── database/                   # PostgreSQL schemas
└── docs/                      # Documentation
```

## 🔧 What Each Service Does

### 1. **User Service** (Port 8001)
- JWT authentication with bcrypt
- OAuth integration (Google, Facebook)
- User profiles and preferences
- Password reset functionality

### 2. **Destination Service** (Port 8002)
- Location search and geocoding
- Weather data integration
- Photo fetching from Unsplash
- Place details and reviews

### 3. **AI Recommendation Service** (Port 8003)
- OpenAI-powered trip suggestions
- ML-based user preference learning
- Personalized itinerary generation
- Smart destination matching

### 4. **Booking Service** (Port 8004)
- Trip planning and management
- Flight, hotel, activity bookings
- Itinerary optimization
- Budget tracking

### 5. **Notification Service** (Port 8005)
- Multi-channel notifications
- Email templates with SendGrid
- SMS via Twilio
- Push notifications with Firebase

### 6. **GraphQL Gateway** (Port 8000)
- Unified API endpoint
- Request routing to microservices
- Authentication middleware
- Query optimization

### 7. **React Frontend** (Port 5173)
- Modern UI with Tailwind CSS
- Authentication flows
- Interactive trip planner
- Real-time notifications
- Responsive design

## 🎨 Key Features

- **Smart Trip Planning**: AI suggests destinations based on preferences
- **Real-time Weather**: Current conditions for any destination
- **Interactive Maps**: Explore places with Google Maps integration
- **Beautiful Photos**: High-quality images for every destination
- **Multi-device Notifications**: Stay updated across all channels
- **Secure Authentication**: JWT-based auth with OAuth options
- **Responsive Design**: Works perfectly on desktop and mobile

## 🔍 Troubleshooting

### Common Issues:

1. **"Module not found" errors**
   ```bash
   conda activate voyagecraft
   pip install -r requirements.txt
   ```

2. **Database connection failed**
   ```bash
   # Check if PostgreSQL is running
   docker-compose ps
   # Or restart services
   docker-compose restart postgres
   ```

3. **API key not working**
   ```bash
   # Verify your .env file
   cat .env | grep API_KEY
   # Test individual APIs
   python test_api_keys.py
   ```

4. **Frontend build errors**
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

## 📚 Next Steps

1. **Customize the UI**: Edit React components in `frontend/src/`
2. **Add new features**: Extend microservices with additional endpoints
3. **Deploy to production**: Use the provided Docker configurations
4. **Scale the system**: Add load balancing and service mesh
5. **Monitor performance**: Integrate with Sentry and analytics

## 🆘 Need Help?

- Check `API_KEYS_SETUP.md` for detailed API setup instructions
- Review `docs/` folder for technical documentation
- Run `python test_api_keys.py` to diagnose API issues
- Check service logs in `logs/` directory

## 🎯 Development Workflow

1. **Make changes** to any service
2. **Test locally** with `npm run dev` (frontend) or service restart
3. **Run tests** with `pytest` (backend) or `npm test` (frontend)
4. **Deploy** using Docker compose or CI/CD pipeline

**Happy coding! 🚀**

---

*VoyageCraft - Your AI-powered travel companion*