"""
Authentication utilities for VoyageCraft microservices.
"""

import os
import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from functools import wraps
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging

logger = logging.getLogger(__name__)

# JWT Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-this-in-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))  # 24 hours

security = HTTPBearer()


class AuthManager:
    """Handles authentication operations."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except jwt.JWTError as e:
            logger.warning(f"Token verification failed: {e}")
            return None
    
    @staticmethod
    def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
        """Extract user ID from JWT token."""
        token = credentials.credentials
        payload = AuthManager.verify_token(token)
        
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return user_id
    
    @staticmethod
    def optional_current_user_id(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[str]:
        """Extract user ID from JWT token (optional)."""
        if not credentials:
            return None
        
        try:
            return AuthManager.get_current_user_id(credentials)
        except HTTPException:
            return None


def create_user_token(user_id: str, email: str, **extra_claims) -> str:
    """Create a token for a user with standard claims."""
    token_data = {
        "sub": user_id,
        "email": email,
        "type": "access",
        **extra_claims
    }
    return AuthManager.create_access_token(token_data)


def create_service_token(service_name: str, permissions: list = None) -> str:
    """Create a token for service-to-service communication."""
    token_data = {
        "sub": f"service:{service_name}",
        "type": "service",
        "permissions": permissions or []
    }
    return AuthManager.create_access_token(token_data, expires_delta=timedelta(hours=1))


def require_auth(f):
    """Decorator to require authentication for a function."""
    @wraps(f)
    async def decorated_function(*args, **kwargs):
        # This would be used in route handlers
        # The actual authentication is handled by FastAPI dependencies
        return await f(*args, **kwargs)
    return decorated_function


def require_permissions(required_permissions: list):
    """Decorator to require specific permissions."""
    def decorator(f):
        @wraps(f)
        async def decorated_function(*args, **kwargs):
            # Extract token and verify permissions
            # This is a placeholder for permission checking logic
            return await f(*args, **kwargs)
        return decorated_function
    return decorator


class TokenValidator:
    """Validates tokens for specific use cases."""
    
    @staticmethod
    def validate_service_token(token: str, required_service: str = None) -> bool:
        """Validate a service-to-service token."""
        payload = AuthManager.verify_token(token)
        if not payload:
            return False
        
        token_type = payload.get("type")
        if token_type != "service":
            return False
        
        if required_service:
            service_name = payload.get("sub", "").replace("service:", "")
            return service_name == required_service
        
        return True
    
    @staticmethod
    def validate_user_token(token: str) -> Optional[Dict[str, Any]]:
        """Validate a user token and return user info."""
        payload = AuthManager.verify_token(token)
        if not payload:
            return None
        
        token_type = payload.get("type")
        if token_type != "access":
            return None
        
        return {
            "user_id": payload.get("sub"),
            "email": payload.get("email"),
            "permissions": payload.get("permissions", [])
        }


# OAuth utilities
class OAuthManager:
    """Handles OAuth authentication."""
    
    @staticmethod
    def generate_state() -> str:
        """Generate a random state for OAuth flow."""
        import secrets
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def create_oauth_url(provider: str, client_id: str, redirect_uri: str, state: str, scopes: list = None) -> str:
        """Create OAuth authorization URL."""
        from urllib.parse import urlencode
        
        base_urls = {
            "google": "https://accounts.google.com/o/oauth2/auth",
            "facebook": "https://www.facebook.com/v12.0/dialog/oauth",
            "github": "https://github.com/login/oauth/authorize"
        }
        
        if provider not in base_urls:
            raise ValueError(f"Unsupported OAuth provider: {provider}")
        
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "state": state,
            "response_type": "code"
        }
        
        if scopes:
            params["scope"] = " ".join(scopes)
        
        if provider == "google":
            params["access_type"] = "offline"
            params["prompt"] = "consent"
        
        return f"{base_urls[provider]}?{urlencode(params)}"


# Password policy utilities
class PasswordPolicy:
    """Validates password strength."""
    
    @staticmethod
    def validate_password(password: str) -> tuple[bool, list]:
        """Validate password strength."""
        errors = []
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        
        if not any(c.isupper() for c in password):
            errors.append("Password must contain at least one uppercase letter")
        
        if not any(c.islower() for c in password):
            errors.append("Password must contain at least one lowercase letter")
        
        if not any(c.isdigit() for c in password):
            errors.append("Password must contain at least one digit")
        
        if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            errors.append("Password must contain at least one special character")
        
        return len(errors) == 0, errors


# Rate limiting utilities (basic implementation)
class RateLimiter:
    """Basic rate limiting functionality."""
    
    def __init__(self):
        self.requests = {}
    
    def is_allowed(self, key: str, limit: int = 60, window: int = 60) -> bool:
        """Check if a request is allowed based on rate limiting."""
        now = datetime.utcnow()
        
        if key not in self.requests:
            self.requests[key] = []
        
        # Remove old requests outside the window
        self.requests[key] = [
            req_time for req_time in self.requests[key]
            if (now - req_time).seconds < window
        ]
        
        # Check if under limit
        if len(self.requests[key]) < limit:
            self.requests[key].append(now)
            return True
        
        return False


# Global rate limiter instance
rate_limiter = RateLimiter()