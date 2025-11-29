# API Documentation

## Overview

VoyageCraft provides a comprehensive GraphQL API for travel planning and management. The API is designed to be intuitive, efficient, and powerful, supporting all the features needed for an AI-powered travel planning application.

## Base URL

- **Development**: `http://localhost:8000/graphql`
- **Production**: `https://voyagecraft.vercel.app/api/graphql`

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## GraphQL Schema

### Types

#### User
```graphql
type User {
  id: String!
  email: String!
  first_name: String!
  last_name: String!
  date_of_birth: String
  phone: String
  profile_image_url: String
  is_verified: Boolean!
  is_active: Boolean!
  created_at: String
}
```

#### Trip
```graphql
type Trip {
  id: String!
  user_id: String!
  title: String!
  description: String
  start_date: String!
  end_date: String!
  status: String!
  budget: Float
  total_cost: Float
  created_at: String
}
```

#### City
```graphql
type City {
  id: String!
  country_id: String!
  name: String!
  latitude: Float!
  longitude: Float!
  timezone: String
  population: Int
  description: String
  image_url: String
  average_cost_per_day: Float
}
```

#### PointOfInterest
```graphql
type PointOfInterest {
  id: String!
  city_id: String!
  name: String!
  category: String!
  subcategory: String
  description: String
  latitude: Float!
  longitude: Float!
  address: String
  phone: String
  website: String
  rating: Float
  price_range: String
}
```

#### Recommendation
```graphql
type Recommendation {
  destinations: [City!]!
  pois: [PointOfInterest!]!
  estimated_cost: Float
  confidence_score: Float
  explanation: String
}
```

#### AuthPayload
```graphql
type AuthPayload {
  access_token: String!
  token_type: String!
  user: User!
}
```

### Queries

#### Get Current User
```graphql
query Me {
  me {
    id
    email
    first_name
    last_name
    is_verified
  }
}
```

#### Get User's Trips
```graphql
query GetTrips {
  trips {
    id
    title
    description
    start_date
    end_date
    status
    budget
    total_cost
  }
}
```

#### Search Cities
```graphql
query SearchCities($search: String, $limit: Int = 20) {
  cities(search: $search, limit: $limit) {
    id
    name
    latitude
    longitude
    description
    image_url
    average_cost_per_day
  }
}
```

#### Get Points of Interest
```graphql
query GetPOIs($cityId: String, $category: String, $limit: Int = 20) {
  points_of_interest(city_id: $cityId, category: $category, limit: $limit) {
    id
    name
    category
    description
    latitude
    longitude
    address
    rating
    price_range
  }
}
```

#### Get AI Recommendations
```graphql
query GetRecommendations($input: RecommendationInput!) {
  recommendations(input: $input) {
    destinations {
      id
      name
      description
      average_cost_per_day
    }
    pois {
      id
      name
      category
      rating
    }
    estimated_cost
    confidence_score
    explanation
  }
}
```

### Mutations

#### Register User
```graphql
mutation Register($input: UserInput!) {
  register(input: $input) {
    access_token
    token_type
    user {
      id
      email
      first_name
      last_name
    }
  }
}
```

Variables:
```json
{
  "input": {
    "email": "user@example.com",
    "password": "securepassword123",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

#### Login User
```graphql
mutation Login($input: LoginInput!) {
  login(input: $input) {
    access_token
    token_type
    user {
      id
      email
      first_name
      last_name
    }
  }
}
```

Variables:
```json
{
  "input": {
    "email": "user@example.com",
    "password": "securepassword123"
  }
}
```

#### Create Trip
```graphql
mutation CreateTrip($input: TripInput!) {
  create_trip(input: $input) {
    id
    title
    description
    start_date
    end_date
    budget
    status
  }
}
```

Variables:
```json
{
  "input": {
    "title": "Amazing Japan Adventure",
    "description": "A two-week journey through Japan's culture and cuisine",
    "start_date": "2024-04-01",
    "end_date": "2024-04-14",
    "budget": 3000.00
  }
}
```

#### Update Trip
```graphql
mutation UpdateTrip($tripId: String!, $input: TripInput!) {
  update_trip(trip_id: $tripId, input: $input) {
    id
    title
    description
    start_date
    end_date
    budget
    status
  }
}
```

#### Delete Trip
```graphql
mutation DeleteTrip($tripId: String!) {
  delete_trip(trip_id: $tripId)
}
```

### Input Types

#### UserInput
```graphql
input UserInput {
  email: String!
  password: String!
  first_name: String!
  last_name: String!
  date_of_birth: String
  phone: String
}
```

#### LoginInput
```graphql
input LoginInput {
  email: String!
  password: String!
}
```

#### TripInput
```graphql
input TripInput {
  title: String!
  description: String
  start_date: String!
  end_date: String!
  budget: Float
}
```

#### RecommendationInput
```graphql
input RecommendationInput {
  destination: String
  budget: Float
  duration_days: Int
  travel_style: [String!]
  interests: [String!]
  query: String
}
```

## Example Usage

### Complete Trip Planning Flow

1. **Register/Login**
```graphql
mutation {
  login(input: {
    email: "traveler@example.com"
    password: "mypassword"
  }) {
    access_token
    user {
      id
      first_name
    }
  }
}
```

2. **Get AI Recommendations**
```graphql
query {
  recommendations(input: {
    query: "I want a 7-day trip to Japan for $2000 focusing on culture and food"
    duration_days: 7
    budget: 2000
    interests: ["culture", "food", "history"]
  }) {
    destinations {
      name
      description
      average_cost_per_day
    }
    explanation
    estimated_cost
  }
}
```

3. **Create Trip**
```graphql
mutation {
  create_trip(input: {
    title: "Japan Cultural Adventure"
    description: "7-day cultural and culinary journey"
    start_date: "2024-05-01"
    end_date: "2024-05-07"
    budget: 2000
  }) {
    id
    title
    status
  }
}
```

4. **Search for Destinations**
```graphql
query {
  cities(search: "Tokyo", limit: 5) {
    id
    name
    description
    average_cost_per_day
  }
}
```

5. **Find Points of Interest**
```graphql
query {
  points_of_interest(city_id: "tokyo-id", category: "restaurant", limit: 10) {
    id
    name
    description
    rating
    price_range
  }
}
```

## Error Handling

The API returns standard GraphQL errors with descriptive messages:

```json
{
  "errors": [
    {
      "message": "Authentication required",
      "locations": [{"line": 2, "column": 3}],
      "path": ["me"]
    }
  ],
  "data": null
}
```

Common error types:
- `Authentication required` - Missing or invalid JWT token
- `User not found` - User doesn't exist
- `Invalid credentials` - Wrong email/password
- `Validation error` - Invalid input data
- `Permission denied` - Insufficient permissions

## Rate Limiting

The API implements rate limiting to ensure fair usage:
- **Authenticated users**: 1000 requests per hour
- **Unauthenticated users**: 100 requests per hour
- **AI recommendations**: 50 requests per hour per user

When rate limited, you'll receive a 429 status code with retry information.

## Development Tools

### GraphQL Playground

Visit `/graphql` in your browser to access the interactive GraphQL playground where you can:
- Explore the schema
- Run queries and mutations
- View documentation
- Test authentication

### Example cURL Commands

**Get schema:**
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{"query": "query IntrospectionQuery { __schema { types { name } } }"}'
```

**Login:**
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{
    "query": "mutation { login(input: {email: \"user@example.com\", password: \"password\"}) { access_token user { id } } }"
  }'
```

**Get user data:**
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"query": "query { me { id email first_name } }"}'
```