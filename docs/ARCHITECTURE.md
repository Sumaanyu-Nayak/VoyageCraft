# Architecture Documentation

## Overview

VoyageCraft is built using a modern microservices architecture that prioritizes scalability, maintainability, and developer experience. The system is designed to handle the complex requirements of AI-powered travel planning while maintaining clear separation of concerns.

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React App     │    │  Mobile App     │    │  Admin Panel    │
│   (Vite)        │    │  (Future)       │    │  (Future)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │  GraphQL Gateway │
                    │  (Strawberry)    │
                    └─────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  User Service   │    │Destination Svc  │    │ Booking Service │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐
│Recommendation   │    │ Notification    │
│Service (AI)     │    │ Service         │
└─────────────────┘    └─────────────────┘
         │                       │
         └───────────────────────┘
                     │
            ┌─────────────────┐
            │ Vercel Postgres │
            │ + Redis Cache   │
            └─────────────────┘
```

## Service Layer Architecture

### 1. Frontend Layer
- **Technology**: React + Vite + TypeScript
- **State Management**: Apollo Client + React Query
- **Styling**: Tailwind CSS
- **Deployment**: Vercel (Static + Edge Functions)

### 2. API Gateway Layer
- **Technology**: FastAPI + Strawberry GraphQL
- **Purpose**: Single entry point for all client requests
- **Features**: 
  - Schema stitching and federation
  - Authentication and authorization
  - Rate limiting and caching
  - Request/response transformation
- **Deployment**: Vercel Functions

### 3. Microservices Layer

#### User Service
- **Purpose**: User management, authentication, preferences
- **Database Schema**: `users`
- **Key Features**:
  - JWT authentication
  - OAuth integration (Google, Facebook)
  - User preferences and profiles
  - Password management

#### Destination Service
- **Purpose**: Geographic data, points of interest, activities
- **Database Schema**: `destinations`
- **Key Features**:
  - Country, city, and POI management
  - Geographic search and filtering
  - Location-based recommendations
  - External API integrations (maps, weather)

#### Booking Service
- **Purpose**: Trip planning, itinerary management, reservations
- **Database Schema**: `bookings`
- **Key Features**:
  - Trip creation and management
  - Itinerary building
  - External booking integrations
  - Cost calculation and tracking

#### Recommendation Service (AI)
- **Purpose**: AI-powered travel recommendations
- **Database Schema**: `recommendations`
- **Key Features**:
  - Machine learning models
  - Natural language processing
  - Personalized recommendations
  - User interaction tracking

#### Notification Service
- **Purpose**: Communication and alerts
- **Database Schema**: `notifications`
- **Key Features**:
  - Email, SMS, and push notifications
  - Template management
  - Scheduled notifications
  - Message queuing

### 4. Data Layer
- **Primary Database**: Vercel Postgres
- **Cache Layer**: Redis
- **File Storage**: Vercel Blob (for images)
- **Search Engine**: PostgreSQL Full-Text Search

## Design Patterns and Principles

### 1. Domain-Driven Design (DDD)
Each service represents a bounded context with its own:
- Domain models
- Business logic
- Data persistence
- API contracts

### 2. CQRS (Command Query Responsibility Segregation)
- Separate read and write operations
- Optimized queries for different use cases
- Event sourcing for audit trails

### 3. Repository Pattern
- Abstract data access layer
- Consistent interface across services
- Easy testing and mocking

### 4. Service Layer Pattern
- Business logic encapsulation
- Transaction management
- Cross-cutting concerns

## Data Architecture

### Database Schema Design

#### Multi-Tenant Schema Approach
```sql
-- Each service has its own schema
CREATE SCHEMA users;      -- User service data
CREATE SCHEMA destinations; -- Destination service data
CREATE SCHEMA bookings;    -- Booking service data
CREATE SCHEMA recommendations; -- AI service data
CREATE SCHEMA notifications;   -- Notification service data
```

#### Benefits:
- **Isolation**: Services can't accidentally access other service data
- **Security**: Schema-level permissions
- **Migration Independence**: Each service manages its own schema
- **Performance**: Optimized indexes per service

### Caching Strategy

#### Multi-Level Caching
1. **Application Level**: In-memory caching for frequently accessed data
2. **Redis Cache**: Distributed caching for session data and temporary results
3. **CDN Level**: Static asset caching via Vercel Edge Network
4. **Database Level**: PostgreSQL query result caching

#### Cache Patterns:
- **Cache-Aside**: Application manages cache
- **Write-Through**: Writes go through cache
- **Write-Behind**: Asynchronous cache updates

## API Design

### GraphQL Schema Federation
```graphql
# User service schema
type User @key(fields: "id") {
  id: ID!
  email: String!
  trips: [Trip!]! @external
}

# Booking service schema
type Trip @key(fields: "id") {
  id: ID!
  user: User! @external
  destinations: [City!]! @external
}

# Destination service schema
type City @key(fields: "id") {
  id: ID!
  trips: [Trip!]! @external
}
```

### RESTful Service APIs
Each microservice also exposes RESTful APIs for:
- Service-to-service communication
- Admin operations
- Health checks
- Monitoring

## Security Architecture

### Authentication Flow
```
1. User login → User Service
2. JWT token generation
3. Token validation in Gateway
4. Service authorization
```

### Authorization Levels
- **Public**: No authentication required
- **User**: Requires valid user token
- **Admin**: Requires admin privileges
- **Service**: Service-to-service communication

### Security Measures
- JWT with short expiration times
- Rate limiting per user/IP
- SQL injection prevention
- XSS protection
- CORS configuration
- Input validation and sanitization

## Deployment Architecture

### Vercel Deployment
```
Frontend (Static) → Vercel Edge Network
GraphQL Gateway → Vercel Functions
```

### Microservices Deployment Options
1. **Container-based**: Docker + Kubernetes
2. **Serverless**: AWS Lambda / Google Cloud Functions
3. **Platform-as-a-Service**: Railway / Render
4. **Traditional**: VPS with Docker Compose

### Environment Strategy
- **Development**: Local Docker Compose
- **Staging**: Cloud deployment with test data
- **Production**: Multi-region deployment

## Monitoring and Observability

### Logging Strategy
- **Structured Logging**: JSON format with consistent fields
- **Correlation IDs**: Track requests across services
- **Log Levels**: DEBUG, INFO, WARN, ERROR, FATAL

### Metrics Collection
- **Application Metrics**: Response times, error rates
- **Business Metrics**: User registrations, trip creations
- **Infrastructure Metrics**: CPU, memory, database performance

### Health Checks
```python
# Service health check endpoint
@app.get("/health")
async def health_check():
    return {
        "service": "user-service",
        "status": "healthy",
        "database": await check_db_health(),
        "cache": await check_redis_health(),
        "external_apis": await check_external_apis()
    }
```

## Scalability Considerations

### Horizontal Scaling
- Stateless service design
- Load balancing across instances
- Database connection pooling
- Cache distribution

### Performance Optimization
- **Database Indexing**: Strategic index placement
- **Query Optimization**: Efficient GraphQL resolvers
- **Caching**: Multi-level caching strategy
- **CDN**: Static asset distribution

### Future Scaling Plans
- Event-driven architecture with message queues
- Read replicas for database scaling
- Microservice decomposition as needed
- Geographic distribution

## Development Workflow

### Local Development
```bash
# Start all services
docker-compose up -d

# Start frontend
cd frontend && npm run dev

# Access services
# Frontend: http://localhost:3000
# GraphQL: http://localhost:8000/graphql
# Services: http://localhost:800[1-5]
```

### Testing Strategy
- **Unit Tests**: Individual component testing
- **Integration Tests**: Service interaction testing
- **End-to-End Tests**: Full user journey testing
- **Load Tests**: Performance and scalability testing

### CI/CD Pipeline
1. **Code Commit** → GitHub
2. **Automated Tests** → GitHub Actions
3. **Build & Package** → Docker images
4. **Deploy Staging** → Automatic deployment
5. **Manual Testing** → QA validation
6. **Deploy Production** → Manual approval

## Technology Stack Summary

### Frontend
- React 18 + TypeScript
- Vite (build tool)
- Apollo Client (GraphQL)
- React Query (data fetching)
- Tailwind CSS (styling)
- React Router (routing)

### Backend
- Python 3.11
- FastAPI (web framework)
- Strawberry GraphQL (GraphQL server)
- AsyncPG (PostgreSQL driver)
- Redis (caching)
- Pydantic (data validation)

### Database & Infrastructure
- Vercel Postgres (database)
- Redis (cache)
- Vercel (frontend + gateway hosting)
- Docker (containerization)
- GitHub Actions (CI/CD)

### AI/ML
- OpenAI API (language processing)
- Sentence Transformers (embeddings)
- Scikit-learn (ML algorithms)
- Pandas (data processing)

This architecture provides a solid foundation that can evolve with the application's needs while maintaining performance, security, and developer productivity.