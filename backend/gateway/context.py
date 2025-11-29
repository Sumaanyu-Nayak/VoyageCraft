"""
GraphQL context management for authentication and request handling.
"""

from typing import Optional, Dict, Any
from fastapi import Request
import sys
sys.path.append("/app/shared")

from auth import AuthManager


async def get_context(request: Request) -> Dict[str, Any]:
    """Get GraphQL context with authentication information."""
    context = {
        "request": request,
        "user_id": None,
        "token": None,
        "is_authenticated": False
    }
    
    # Extract token from Authorization header
    authorization = request.headers.get("Authorization")
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        context["token"] = token
        
        # Verify token and extract user info
        auth_manager = AuthManager()
        payload = auth_manager.verify_token(token)
        
        if payload:
            context["user_id"] = payload.get("sub")
            context["is_authenticated"] = True
            context["email"] = payload.get("email")
            context["token_type"] = payload.get("type")
    
    return context


def require_auth(context: Dict[str, Any]) -> str:
    """Helper function to require authentication and return user ID."""
    if not context.get("is_authenticated"):
        raise Exception("Authentication required")
    
    user_id = context.get("user_id")
    if not user_id:
        raise Exception("Invalid authentication")
    
    return user_id