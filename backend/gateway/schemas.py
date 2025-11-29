"""
GraphQL schemas for VoyageCraft Gateway.
"""

from typing import List, Optional
import strawberry
import httpx
import os

# Import shared modules
import sys
sys.path.append("/app/shared")

from models import UserResponse, UserCreate, LoginRequest, TripResponse, CityResponse, POIResponse

# Service URLs
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8001")
DESTINATION_SERVICE_URL = os.getenv("DESTINATION_SERVICE_URL", "http://localhost:8002")
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://localhost:8003")
RECOMMENDATION_SERVICE_URL = os.getenv("RECOMMENDATION_SERVICE_URL", "http://localhost:8004")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://localhost:8005")


# GraphQL Types
@strawberry.type
class User:
    id: str
    email: str
    first_name: str
    last_name: str
    date_of_birth: Optional[str] = None
    phone: Optional[str] = None
    profile_image_url: Optional[str] = None
    is_verified: bool = False
    is_active: bool = True
    created_at: Optional[str] = None


@strawberry.type
class AuthPayload:
    access_token: str
    token_type: str
    user: User


@strawberry.type
class Trip:
    id: str
    user_id: str
    title: str
    description: Optional[str] = None
    start_date: str
    end_date: str
    status: str
    budget: Optional[float] = None
    total_cost: Optional[float] = None
    created_at: Optional[str] = None


@strawberry.type
class City:
    id: str
    country_id: str
    name: str
    latitude: float
    longitude: float
    timezone: Optional[str] = None
    population: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    average_cost_per_day: Optional[float] = None


@strawberry.type
class PointOfInterest:
    id: str
    city_id: str
    name: str
    category: str
    subcategory: Optional[str] = None
    description: Optional[str] = None
    latitude: float
    longitude: float
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = None
    price_range: Optional[str] = None


@strawberry.type
class Recommendation:
    destinations: List[City]
    pois: List[PointOfInterest]
    estimated_cost: Optional[float] = None
    confidence_score: Optional[float] = None
    explanation: Optional[str] = None


# Input Types
@strawberry.input
class UserInput:
    email: str
    password: str
    first_name: str
    last_name: str
    date_of_birth: Optional[str] = None
    phone: Optional[str] = None


@strawberry.input
class LoginInput:
    email: str
    password: str


@strawberry.input
class TripInput:
    title: str
    description: Optional[str] = None
    start_date: str
    end_date: str
    budget: Optional[float] = None


@strawberry.input
class RecommendationInput:
    destination: Optional[str] = None
    budget: Optional[float] = None
    duration_days: Optional[int] = None
    travel_style: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    query: Optional[str] = None


# Query resolvers
@strawberry.type
class Query:
    @strawberry.field
    async def me(self, info) -> Optional[User]:
        """Get current user."""
        context = info.context
        if not context.get("user_id"):
            return None
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{USER_SERVICE_URL}/users/me",
                    headers={"Authorization": f"Bearer {context.get('token')}"}
                )
                if response.status_code == 200:
                    user_data = response.json()
                    return User(**user_data)
            except Exception as e:
                print(f"Error fetching user: {e}")
        
        return None
    
    @strawberry.field
    async def trips(self, info) -> List[Trip]:
        """Get user's trips."""
        context = info.context
        if not context.get("user_id"):
            return []
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{BOOKING_SERVICE_URL}/trips",
                    headers={"Authorization": f"Bearer {context.get('token')}"}
                )
                if response.status_code == 200:
                    trips_data = response.json()
                    return [Trip(**trip) for trip in trips_data]
            except Exception as e:
                print(f"Error fetching trips: {e}")
        
        return []
    
    @strawberry.field
    async def cities(self, search: Optional[str] = None, limit: int = 20) -> List[City]:
        """Search cities."""
        async with httpx.AsyncClient() as client:
            try:
                params = {"limit": limit}
                if search:
                    params["search"] = search
                
                response = await client.get(
                    f"{DESTINATION_SERVICE_URL}/cities",
                    params=params
                )
                if response.status_code == 200:
                    cities_data = response.json()
                    return [City(**city) for city in cities_data]
            except Exception as e:
                print(f"Error fetching cities: {e}")
        
        return []
    
    @strawberry.field
    async def points_of_interest(
        self,
        city_id: Optional[str] = None,
        category: Optional[str] = None,
        limit: int = 20
    ) -> List[PointOfInterest]:
        """Get points of interest."""
        async with httpx.AsyncClient() as client:
            try:
                params = {"limit": limit}
                if city_id:
                    params["city_id"] = city_id
                if category:
                    params["category"] = category
                
                response = await client.get(
                    f"{DESTINATION_SERVICE_URL}/pois",
                    params=params
                )
                if response.status_code == 200:
                    pois_data = response.json()
                    return [PointOfInterest(**poi) for poi in pois_data]
            except Exception as e:
                print(f"Error fetching POIs: {e}")
        
        return []
    
    @strawberry.field
    async def recommendations(
        self,
        info,
        input: RecommendationInput
    ) -> Optional[Recommendation]:
        """Get AI-powered recommendations."""
        context = info.context
        
        async with httpx.AsyncClient() as client:
            try:
                headers = {}
                if context.get("token"):
                    headers["Authorization"] = f"Bearer {context.get('token')}"
                
                response = await client.post(
                    f"{RECOMMENDATION_SERVICE_URL}/recommendations",
                    json=strawberry.asdict(input),
                    headers=headers
                )
                if response.status_code == 200:
                    rec_data = response.json()
                    return Recommendation(
                        destinations=[City(**dest) for dest in rec_data.get("destinations", [])],
                        pois=[PointOfInterest(**poi) for poi in rec_data.get("pois", [])],
                        estimated_cost=rec_data.get("estimated_cost"),
                        confidence_score=rec_data.get("confidence_score"),
                        explanation=rec_data.get("explanation")
                    )
            except Exception as e:
                print(f"Error fetching recommendations: {e}")
        
        return None


# Mutation resolvers
@strawberry.type
class Mutation:
    @strawberry.mutation
    async def register(self, input: UserInput) -> AuthPayload:
        """Register a new user."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{USER_SERVICE_URL}/auth/register",
                    json=strawberry.asdict(input)
                )
                if response.status_code == 200:
                    result = response.json()
                    
                    # Login the user after registration
                    login_response = await client.post(
                        f"{USER_SERVICE_URL}/auth/login",
                        json={"email": input.email, "password": input.password}
                    )
                    
                    if login_response.status_code == 200:
                        login_data = login_response.json()
                        return AuthPayload(
                            access_token=login_data["access_token"],
                            token_type=login_data["token_type"],
                            user=User(**login_data["user"])
                        )
                
                raise Exception("Registration failed")
            except Exception as e:
                print(f"Registration error: {e}")
                raise Exception("Registration failed")
    
    @strawberry.mutation
    async def login(self, input: LoginInput) -> AuthPayload:
        """Login user."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{USER_SERVICE_URL}/auth/login",
                    json=strawberry.asdict(input)
                )
                if response.status_code == 200:
                    login_data = response.json()
                    return AuthPayload(
                        access_token=login_data["access_token"],
                        token_type=login_data["token_type"],
                        user=User(**login_data["user"])
                    )
                else:
                    raise Exception("Invalid credentials")
            except Exception as e:
                print(f"Login error: {e}")
                raise Exception("Login failed")
    
    @strawberry.mutation
    async def create_trip(self, info, input: TripInput) -> Trip:
        """Create a new trip."""
        context = info.context
        if not context.get("user_id"):
            raise Exception("Authentication required")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{BOOKING_SERVICE_URL}/trips",
                    json=strawberry.asdict(input),
                    headers={"Authorization": f"Bearer {context.get('token')}"}
                )
                if response.status_code == 200:
                    trip_data = response.json()
                    return Trip(**trip_data)
                else:
                    raise Exception("Failed to create trip")
            except Exception as e:
                print(f"Trip creation error: {e}")
                raise Exception("Failed to create trip")
    
    @strawberry.mutation
    async def update_trip(self, info, trip_id: str, input: TripInput) -> Trip:
        """Update a trip."""
        context = info.context
        if not context.get("user_id"):
            raise Exception("Authentication required")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.put(
                    f"{BOOKING_SERVICE_URL}/trips/{trip_id}",
                    json=strawberry.asdict(input),
                    headers={"Authorization": f"Bearer {context.get('token')}"}
                )
                if response.status_code == 200:
                    trip_data = response.json()
                    return Trip(**trip_data)
                else:
                    raise Exception("Failed to update trip")
            except Exception as e:
                print(f"Trip update error: {e}")
                raise Exception("Failed to update trip")
    
    @strawberry.mutation
    async def delete_trip(self, info, trip_id: str) -> bool:
        """Delete a trip."""
        context = info.context
        if not context.get("user_id"):
            raise Exception("Authentication required")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.delete(
                    f"{BOOKING_SERVICE_URL}/trips/{trip_id}",
                    headers={"Authorization": f"Bearer {context.get('token')}"}
                )
                return response.status_code == 200
            except Exception as e:
                print(f"Trip deletion error: {e}")
                return False