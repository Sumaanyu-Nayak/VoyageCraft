"""
User Service - Main FastAPI application for user management.
"""

import os
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials

# Import shared modules
import sys
sys.path.append("/app/shared")

from database.manager import get_database_manager, check_database_health
from auth import AuthManager, create_user_token
from models import (
    UserCreate, UserUpdate, UserResponse, UserPreferences,
    LoginRequest, LoginResponse, APIResponse, HealthCheck
)

# Import local modules
from repositories import UserRepository, UserPreferencesRepository
from services import UserService, AuthService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database schema for this service
SCHEMA = "users"

# Initialize database manager
db_manager = get_database_manager(SCHEMA)

# Initialize repositories
user_repo = UserRepository()
preferences_repo = UserPreferencesRepository()

# Initialize services
user_service = UserService(user_repo, preferences_repo)
auth_service = AuthService(user_repo)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup
    await db_manager.initialize()
    logger.info("User service started successfully")
    yield
    # Shutdown
    await db_manager.close()
    logger.info("User service shut down")


# Create FastAPI app
app = FastAPI(
    title="VoyageCraft User Service",
    description="User management and authentication service for VoyageCraft",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint."""
    db_healthy = await check_database_health(SCHEMA)
    
    return HealthCheck(
        service="user-service",
        status="healthy" if db_healthy else "unhealthy",
        timestamp=datetime.utcnow(),
        version="1.0.0",
        database="healthy" if db_healthy else "unhealthy"
    )


# Authentication endpoints
@app.post("/auth/register", response_model=APIResponse)
async def register(user_data: UserCreate):
    """Register a new user."""
    try:
        user = await auth_service.register(user_data)
        return APIResponse(
            success=True,
            message="User registered successfully",
            data={"user": user}
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")


@app.post("/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """Authenticate user and return access token."""
    try:
        result = await auth_service.login(login_data.email, login_data.password)
        return result
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(status_code=500, detail="Login failed")


@app.post("/auth/logout", response_model=APIResponse)
async def logout(user_id: str = Depends(AuthManager.get_current_user_id)):
    """Logout user (placeholder for token blacklisting)."""
    # In a production system, you would blacklist the token
    return APIResponse(
        success=True,
        message="Logged out successfully"
    )


@app.post("/auth/refresh", response_model=APIResponse)
async def refresh_token(user_id: str = Depends(AuthManager.get_current_user_id)):
    """Refresh access token."""
    try:
        user = await user_service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        new_token = create_user_token(user_id, user.email)
        return APIResponse(
            success=True,
            data={"access_token": new_token, "token_type": "bearer"}
        )
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise HTTPException(status_code=500, detail="Token refresh failed")


# User management endpoints
@app.get("/users/me", response_model=UserResponse)
async def get_current_user(user_id: str = Depends(AuthManager.get_current_user_id)):
    """Get current user profile."""
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put("/users/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Update current user profile."""
    try:
        user = await user_service.update_user(user_id, user_data)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except Exception as e:
        logger.error(f"User update failed: {e}")
        raise HTTPException(status_code=500, detail="User update failed")


@app.delete("/users/me", response_model=APIResponse)
async def delete_current_user(user_id: str = Depends(AuthManager.get_current_user_id)):
    """Delete current user account."""
    try:
        success = await user_service.delete_user(user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        
        return APIResponse(
            success=True,
            message="User account deleted successfully"
        )
    except Exception as e:
        logger.error(f"User deletion failed: {e}")
        raise HTTPException(status_code=500, detail="User deletion failed")


# User preferences endpoints
@app.get("/users/me/preferences", response_model=UserPreferences)
async def get_user_preferences(user_id: str = Depends(AuthManager.get_current_user_id)):
    """Get user preferences."""
    preferences = await user_service.get_user_preferences(user_id)
    if not preferences:
        # Return default preferences if none exist
        return UserPreferences(user_id=user_id)
    return preferences


@app.put("/users/me/preferences", response_model=UserPreferences)
async def update_user_preferences(
    preferences_data: UserPreferences,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Update user preferences."""
    try:
        preferences_data.user_id = user_id  # Ensure user_id matches
        preferences = await user_service.update_user_preferences(user_id, preferences_data)
        return preferences
    except Exception as e:
        logger.error(f"Preferences update failed: {e}")
        raise HTTPException(status_code=500, detail="Preferences update failed")


# Admin endpoints (protected by service token)
@app.get("/admin/users/{user_id}", response_model=UserResponse)
async def get_user_by_id_admin(user_id: str):
    """Get user by ID (admin only)."""
    # TODO: Add service authentication
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/admin/users", response_model=list[UserResponse])
async def list_users_admin(skip: int = 0, limit: int = 100):
    """List users (admin only)."""
    # TODO: Add service authentication
    users = await user_service.list_users(skip, limit)
    return users


# OAuth endpoints (placeholder)
@app.get("/auth/oauth/{provider}")
async def oauth_login(provider: str):
    """Initiate OAuth login flow."""
    # TODO: Implement OAuth flow
    raise HTTPException(status_code=501, detail="OAuth not implemented yet")


@app.get("/auth/oauth/{provider}/callback")
async def oauth_callback(provider: str, code: str, state: str):
    """Handle OAuth callback."""
    # TODO: Implement OAuth callback
    raise HTTPException(status_code=501, detail="OAuth callback not implemented yet")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)