from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.core import security
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import User as UserSchema, UserCreate, Token

"""
Authentication API Routes

These endpoints handle user registration, login, and token management.
They use OAuth2 standards for compatibility with frontend frameworks.
"""

# Create router for authentication endpoints
router = APIRouter()

@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
def register_user(
    user_create: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user account.
    
    This endpoint:
    1. Validates the input data using UserCreate schema
    2. Checks if username/email already exists
    3. Hashes the password securely
    4. Creates the user in the database
    5. Returns the created user (without password)
    
    Frontend usage:
    POST /api/v1/auth/register
    {
        "email": "user@example.com",
        "username": "username", 
        "password": "securepassword",
        "full_name": "John Doe"
    }
    """
    

    
    # Check if user already exists by email /
    existing_user = db.query(User).filter(User.email == user_create.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Check if username already exists  
    existing_username = db.query(User).filter(User.username == user_create.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Username already taken"
        )
    
    # Hash the password before storing
    hashed_password = security.get_password_hash(user_create.password)
    
    # Create the user object
    db_user = User(
        email=user_create.email,
        username=user_create.username,
        hashed_password=hashed_password,
        full_name=user_create.full_name,
        location=user_create.location,
        monthly_carbon_target=user_create.monthly_carbon_target or 2.0
    )
    
    # Save to database
    db.add(db_user)
    db.commit()
    db.refresh(db_user)  # Get the created user with ID
    
    return db_user

@router.post("/login", response_model=Token)
def login_user(
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
):
    """
    Authenticate user and return JWT token.
    
    Uses OAuth2PasswordRequestForm which expects:
    - username (can be username or email)
    - password
    
    Returns JWT token that frontend will include in subsequent requests.
    
    Frontend usage:
    POST /api/v1/auth/login
    Content-Type: application/x-www-form-urlencoded
    
    username=johndoe&password=secret
    """
    
    # Try to find user by username first, then by email
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user:
        # If not found by username, try email
        user = db.query(User).filter(User.email == form_data.username).first()
    
    # Check if user exists and password is correct
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account"
        )
    
    # Create JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.username},  # "sub" is the standard JWT claim for subject
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/test-token", response_model=UserSchema)
def test_token(
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Test endpoint to verify JWT token is working.
    
    This endpoint requires a valid JWT token and returns the current user.
    Useful for:
    - Frontend to verify tokens are still valid
    - Testing authentication is working
    - Getting current user information
    
    Frontend usage:
    POST /api/v1/auth/test-token
    Authorization: Bearer <jwt_token>
    """
    return current_user