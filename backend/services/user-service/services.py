"""
User Service - Business logic layer.
"""

import uuid
from typing import Optional, List
import sys
sys.path.append("/app/shared")

from auth import AuthManager, create_user_token
from models import UserCreate, UserUpdate, UserResponse, UserPreferences, LoginResponse
from repositories import UserRepository, UserPreferencesRepository


class UserService:
    """Service for user-related operations."""
    
    def __init__(self, user_repo: UserRepository, preferences_repo: UserPreferencesRepository):
        self.user_repo = user_repo
        self.preferences_repo = preferences_repo
        self.auth_manager = AuthManager()
    
    async def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """Get user by ID."""
        user_data = await self.user_repo.find_by_id(user_id)
        if not user_data:
            return None
        
        return UserResponse(**user_data)
    
    async def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        """Get user by email."""
        user_data = await self.user_repo.find_by_email(email)
        if not user_data:
            return None
        
        return UserResponse(**user_data)
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[UserResponse]:
        """Update user information."""
        updated_user = await self.user_repo.update_user(user_id, user_data)
        if not updated_user:
            return None
        
        return UserResponse(**updated_user)
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete user account."""
        # Delete user preferences first
        await self.preferences_repo.delete_preferences(user_id)
        
        # Soft delete user (deactivate instead of hard delete)
        result = await self.user_repo.deactivate_user(user_id)
        return result is not None
    
    async def verify_user(self, user_id: str) -> bool:
        """Verify user account."""
        result = await self.user_repo.verify_user(user_id)
        return result is not None
    
    async def list_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        """List users with pagination."""
        users_data = await self.user_repo.find_all(limit, skip)
        return [UserResponse(**user) for user in users_data]
    
    async def search_users(self, query: str, limit: int = 50) -> List[UserResponse]:
        """Search users by name or email."""
        users_data = await self.user_repo.search_users(query, limit)
        return [UserResponse(**user) for user in users_data]
    
    async def get_user_count(self) -> int:
        """Get total number of users."""
        return await self.user_repo.get_user_count()
    
    async def get_user_preferences(self, user_id: str) -> Optional[UserPreferences]:
        """Get user preferences."""
        preferences_data = await self.preferences_repo.find_by_user_id(user_id)
        if not preferences_data:
            return None
        
        return UserPreferences(**preferences_data)
    
    async def update_user_preferences(self, user_id: str, preferences_data: UserPreferences) -> UserPreferences:
        """Update user preferences."""
        updated_preferences = await self.preferences_repo.update_preferences(user_id, preferences_data)
        return UserPreferences(**updated_preferences)


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
        self.auth_manager = AuthManager()
    
    async def register(self, user_data: UserCreate) -> UserResponse:
        """Register a new user."""
        # Check if user already exists
        existing_user = await self.user_repo.find_by_email(user_data.email)
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Hash password
        password_hash = self.auth_manager.hash_password(user_data.password)
        
        # Create user
        new_user = await self.user_repo.create_user(user_data, password_hash)
        
        return UserResponse(**new_user)
    
    async def login(self, email: str, password: str) -> LoginResponse:
        """Authenticate user and return login response."""
        # Find user by email
        user_data = await self.user_repo.find_by_email(email)
        if not user_data:
            raise ValueError("Invalid email or password")
        
        # Check if user is active
        if not user_data.get("is_active", True):
            raise ValueError("Account is deactivated")
        
        # Verify password
        if not self.auth_manager.verify_password(password, user_data["password_hash"]):
            raise ValueError("Invalid email or password")
        
        # Create access token
        access_token = create_user_token(
            user_id=str(user_data["id"]),
            email=user_data["email"]
        )
        
        # Create user response
        user_response = UserResponse(**user_data)
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=user_response
        )
    
    async def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Change user password."""
        # Get user data
        user_data = await self.user_repo.find_by_id(user_id)
        if not user_data:
            raise ValueError("User not found")
        
        # Verify old password
        if not self.auth_manager.verify_password(old_password, user_data["password_hash"]):
            raise ValueError("Invalid current password")
        
        # Hash new password
        new_password_hash = self.auth_manager.hash_password(new_password)
        
        # Update password
        result = await self.user_repo.update(user_id, {"password_hash": new_password_hash})
        return result is not None
    
    async def reset_password(self, email: str) -> bool:
        """Initiate password reset process."""
        # Find user by email
        user_data = await self.user_repo.find_by_email(email)
        if not user_data:
            # Don't reveal if email exists or not
            return True
        
        # Generate reset token (simplified for now)
        reset_token = self.auth_manager.create_access_token(
            {"sub": str(user_data["id"]), "type": "password_reset"},
            expires_delta=timedelta(hours=1)
        )
        
        # TODO: Send reset email with token
        # For now, just log the token
        print(f"Password reset token for {email}: {reset_token}")
        
        return True
    
    async def verify_reset_token(self, token: str) -> Optional[str]:
        """Verify password reset token and return user ID."""
        payload = self.auth_manager.verify_token(token)
        if not payload or payload.get("type") != "password_reset":
            return None
        
        return payload.get("sub")
    
    async def complete_password_reset(self, token: str, new_password: str) -> bool:
        """Complete password reset with new password."""
        user_id = await self.verify_reset_token(token)
        if not user_id:
            raise ValueError("Invalid or expired reset token")
        
        # Hash new password
        new_password_hash = self.auth_manager.hash_password(new_password)
        
        # Update password
        result = await self.user_repo.update(user_id, {"password_hash": new_password_hash})
        return result is not None


class OAuthService:
    """Service for OAuth authentication."""
    
    def __init__(self, user_repo: UserRepository, oauth_repo):
        self.user_repo = user_repo
        self.oauth_repo = oauth_repo
        self.auth_manager = AuthManager()
    
    async def handle_oauth_callback(
        self,
        provider: str,
        code: str,
        state: str
    ) -> LoginResponse:
        """Handle OAuth callback and create/login user."""
        # TODO: Implement OAuth token exchange
        # This is a placeholder implementation
        
        # Exchange code for access token with provider
        # Get user info from provider
        # Create or find user
        # Return login response
        
        raise NotImplementedError("OAuth implementation pending")
    
    async def link_oauth_account(
        self,
        user_id: str,
        provider: str,
        provider_user_id: str,
        access_token: str,
        refresh_token: Optional[str] = None
    ) -> bool:
        """Link OAuth account to existing user."""
        try:
            await self.oauth_repo.create_oauth_account(
                user_id=user_id,
                provider=provider,
                provider_user_id=provider_user_id,
                access_token=access_token,
                refresh_token=refresh_token
            )
            return True
        except Exception:
            return False
    
    async def unlink_oauth_account(self, user_id: str, provider: str) -> bool:
        """Unlink OAuth account from user."""
        # Find OAuth account
        oauth_accounts = await self.oauth_repo.find_by_user_id(user_id)
        oauth_account = next(
            (acc for acc in oauth_accounts if acc["provider"] == provider),
            None
        )
        
        if not oauth_account:
            return False
        
        return await self.oauth_repo.delete_oauth_account(oauth_account["id"])