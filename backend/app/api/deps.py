from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verify_token
from app.models import user, carbon  # Import both models
from app.models.user import User

"""
API Dependencies with Debug Logging

These functions provide common functionality across API endpoints:
- Database session management
- User authentication
- Authorization checks
"""

# HTTP Bearer token security scheme
security = HTTPBearer()

def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(security)
) -> User:
    """
    Extract and validate the current user from JWT token.
    Now includes debug logging to help troubleshoot authentication issues.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    print(f"DEBUG: ===== AUTHENTICATION ATTEMPT =====")
    print(f"DEBUG: Received token object: {type(token)}")
    
    try:
        # Extract token from HTTPBearer object
        token_str = token.credentials
        print(f"DEBUG: Extracted token string (first 50 chars): {token_str[:50]}...")
        print(f"DEBUG: Full token length: {len(token_str)}")
        
        # Test the token verification step by step
        print("DEBUG: Testing token verification...")
        
        # Import here to avoid circular imports during debug
        from app.core.security import verify_token
        username = verify_token(token_str)
        print(f"DEBUG: Token verification result: {username}")
        
        if username is None:
            print("DEBUG: Token verification returned None - token is invalid or expired")
            raise credentials_exception
            
        print(f"DEBUG: Token successfully verified for username: {username}")
        
        # Look up the user in the database
        print("DEBUG: Looking up user in database...")
        user = db.query(User).filter(User.username == username).first()
        
        if user:
            print(f"DEBUG: User found in database: {user.username}, Active: {user.is_active}")
        else:
            print("DEBUG: User not found in database")
            raise credentials_exception
        
        print(f"DEBUG: Authentication successful for user: {user.username}")
        return user
        
    except AttributeError as e:
        print(f"DEBUG: Token extraction failed - AttributeError: {e}")
        raise credentials_exception
    except Exception as e:
        print(f"DEBUG: Unexpected error during authentication: {e}")
        raise credentials_exception

def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Ensure the current user account is active.
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user