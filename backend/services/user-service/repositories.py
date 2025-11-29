"""
User Service - Repository layer for database operations.
"""

import uuid
from typing import Optional, List, Dict, Any
import sys
sys.path.append("/app/shared")

from database.manager import BaseRepository
from models import UserCreate, UserUpdate, UserResponse, UserPreferences


class UserRepository(BaseRepository):
    """Repository for user operations."""
    
    def __init__(self):
        super().__init__("users", "users")
    
    async def find_by_email(self, email: str) -> Optional[Dict]:
        """Find a user by email."""
        query = f"SELECT * FROM {self.schema}.{self.table} WHERE email = $1"
        return await self.db.execute_one(query, email)
    
    async def create_user(self, user_data: UserCreate, password_hash: str) -> Dict:
        """Create a new user."""
        data = {
            "email": user_data.email,
            "password_hash": password_hash,
            "first_name": user_data.first_name,
            "last_name": user_data.last_name,
            "date_of_birth": user_data.date_of_birth,
            "phone": user_data.phone,
        }
        return await self.create(data)
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[Dict]:
        """Update user information."""
        # Only update fields that are provided
        update_data = {}
        if user_data.first_name is not None:
            update_data["first_name"] = user_data.first_name
        if user_data.last_name is not None:
            update_data["last_name"] = user_data.last_name
        if user_data.date_of_birth is not None:
            update_data["date_of_birth"] = user_data.date_of_birth
        if user_data.phone is not None:
            update_data["phone"] = user_data.phone
        if user_data.profile_image_url is not None:
            update_data["profile_image_url"] = user_data.profile_image_url
        
        if not update_data:
            return await self.find_by_id(user_id)
        
        return await self.update(user_id, update_data)
    
    async def verify_user(self, user_id: str) -> Optional[Dict]:
        """Mark user as verified."""
        return await self.update(user_id, {"is_verified": True})
    
    async def deactivate_user(self, user_id: str) -> Optional[Dict]:
        """Mark user as inactive."""
        return await self.update(user_id, {"is_active": False})
    
    async def get_user_count(self) -> int:
        """Get total number of users."""
        return await self.count()
    
    async def search_users(self, query: str, limit: int = 50) -> List[Dict]:
        """Search users by name or email."""
        search_query = f"""
            SELECT * FROM {self.schema}.{self.table}
            WHERE (first_name ILIKE $1 OR last_name ILIKE $1 OR email ILIKE $1)
            AND is_active = true
            ORDER BY created_at DESC
            LIMIT $2
        """
        pattern = f"%{query}%"
        results = await self.db.execute_query(search_query, pattern, limit)
        return [dict(row) for row in results]


class UserPreferencesRepository(BaseRepository):
    """Repository for user preferences operations."""
    
    def __init__(self):
        super().__init__("users", "user_preferences")
    
    async def find_by_user_id(self, user_id: str) -> Optional[Dict]:
        """Find preferences by user ID."""
        query = f"SELECT * FROM {self.schema}.{self.table} WHERE user_id = $1"
        return await self.db.execute_one(query, user_id)
    
    async def create_preferences(self, preferences_data: UserPreferences) -> Dict:
        """Create user preferences."""
        data = {
            "user_id": preferences_data.user_id,
            "travel_style": preferences_data.travel_style,
            "budget_range": preferences_data.budget_range,
            "preferred_activities": preferences_data.preferred_activities,
            "dietary_restrictions": preferences_data.dietary_restrictions,
            "accessibility_needs": preferences_data.accessibility_needs,
            "language_preferences": preferences_data.language_preferences,
        }
        return await self.create(data)
    
    async def update_preferences(self, user_id: str, preferences_data: UserPreferences) -> Optional[Dict]:
        """Update user preferences."""
        # Check if preferences exist
        existing = await self.find_by_user_id(user_id)
        
        data = {
            "travel_style": preferences_data.travel_style,
            "budget_range": preferences_data.budget_range,
            "preferred_activities": preferences_data.preferred_activities,
            "dietary_restrictions": preferences_data.dietary_restrictions,
            "accessibility_needs": preferences_data.accessibility_needs,
            "language_preferences": preferences_data.language_preferences,
        }
        
        if existing:
            # Update existing preferences
            query = f"""
                UPDATE {self.schema}.{self.table}
                SET travel_style = $2,
                    budget_range = $3,
                    preferred_activities = $4,
                    dietary_restrictions = $5,
                    accessibility_needs = $6,
                    language_preferences = $7,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = $1
                RETURNING *
            """
            result = await self.db.execute_one(
                query,
                user_id,
                data["travel_style"],
                data["budget_range"],
                data["preferred_activities"],
                data["dietary_restrictions"],
                data["accessibility_needs"],
                data["language_preferences"]
            )
        else:
            # Create new preferences
            data["user_id"] = user_id
            result = await self.create(data)
        
        return result
    
    async def delete_preferences(self, user_id: str) -> bool:
        """Delete user preferences."""
        query = f"DELETE FROM {self.schema}.{self.table} WHERE user_id = $1"
        result = await self.db.execute_command(query, user_id)
        return result.split()[-1] == "1"


class OAuthAccountRepository(BaseRepository):
    """Repository for OAuth account operations."""
    
    def __init__(self):
        super().__init__("users", "oauth_accounts")
    
    async def find_by_provider_user_id(self, provider: str, provider_user_id: str) -> Optional[Dict]:
        """Find OAuth account by provider and provider user ID."""
        query = f"SELECT * FROM {self.schema}.{self.table} WHERE provider = $1 AND provider_user_id = $2"
        return await self.db.execute_one(query, provider, provider_user_id)
    
    async def find_by_user_id(self, user_id: str) -> List[Dict]:
        """Find all OAuth accounts for a user."""
        query = f"SELECT * FROM {self.schema}.{self.table} WHERE user_id = $1"
        results = await self.db.execute_query(query, user_id)
        return [dict(row) for row in results]
    
    async def create_oauth_account(
        self,
        user_id: str,
        provider: str,
        provider_user_id: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        expires_at: Optional[str] = None
    ) -> Dict:
        """Create OAuth account link."""
        data = {
            "user_id": user_id,
            "provider": provider,
            "provider_user_id": provider_user_id,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
        }
        return await self.create(data)
    
    async def update_oauth_tokens(
        self,
        oauth_account_id: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        expires_at: Optional[str] = None
    ) -> Optional[Dict]:
        """Update OAuth account tokens."""
        data = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
        }
        return await self.update(oauth_account_id, data)
    
    async def delete_oauth_account(self, oauth_account_id: str) -> bool:
        """Delete OAuth account."""
        return await self.delete(oauth_account_id)