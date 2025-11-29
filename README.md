# VoyageCraft 🌍

An AI-powered travel planning application that helps users create personalized trip itineraries based on their preferences, budget, time, and location.

## Architecture Overview

VoyageCraft is built using a modern microservices architecture with the following components:

### Frontend
- **Technology**: React + Vite + TypeScript
- **UI Framework**: Tailwind CSS
- **Features**: Trip planner, itinerary builder, map integration, responsive design
- **Deployment**: Vercel with automatic CI/CD

### Backend
- **Architecture**: Python-based microservices
- **API**: GraphQL gateway for efficient querying
- **Services**:
  - Gateway Service (GraphQL API)
  - User Service (Authentication & Profiles)
  - Destination Service (Places & Activities)
  - Booking Service (Reservations & External APIs)
  - Recommendation Service (AI-powered suggestions)
  - Notification Service (Email/SMS/Push notifications)

### Database
- **Technology**: Vercel Postgres
- **Architecture**: Separate schemas per microservice for data isolation

### AI Features
- Personalized itinerary generation
- Smart recommendations using ML
- NLP-powered query handling
- Budget-based optimization

## Project Structure

```
VoyageCraft/
├── frontend/                  # React + Vite application
├── backend/
│   ├── gateway/              # GraphQL gateway service
│   ├── services/             # Individual microservices
│   │   ├── user-service/
│   │   ├── destination-service/
│   │   ├── booking-service/
│   │   ├── recommendation-service/
│   │   └── notification-service/
│   └── shared/               # Shared utilities and models
├── docs/                     # Documentation
└── scripts/                  # Development and deployment scripts
```

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (or Vercel Postgres)

### Local Development

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd VoyageCraft
   ```

2. **Frontend setup**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Backend setup**:
   ```bash
   cd backend
   docker-compose up -d
   ```

4. **Environment variables**:
   Copy `.env.example` files and configure your environment variables.

## Deployment

### Frontend (Vercel)
- Automatic deployment on push to main branch
- Environment variables configured in Vercel dashboard

### Backend Services
- Gateway service deployed as Vercel Function
- Other microservices containerized and deployed separately

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.