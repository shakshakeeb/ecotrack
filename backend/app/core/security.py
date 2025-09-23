# Standard library imports
from datetime import datetime, timedelta
from typing import Optional

# Third-party imports
from jose import JWTError, jwt
from passlib.context import CryptContext

# Local application imports
from .config import settings

# Initialize password hashing context using bcrypt
# bcrypt is a password-hashing function designed to be slow and resistant to brute-force attacks
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create a new JWT access token.
    
    Args:
        data (dict): Payload data to encode in the token
        expires_delta (Optional[timedelta]): Token expiration time delta
    
    Returns:
        str: Encoded JWT token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        # Default expiration time of 15 minutes if not specified
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    # Encode the token using the secret key and specified algorithm
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    
    Args:
        plain_password (str): The password in plain text
        hashed_password (str): The hashed password to compare against
    
    Returns:
        bool: True if passwords match, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    Generate a hash from a plain password.
    
    Args:
        password (str): Plain text password to hash
    
    Returns:
        str: Hashed password
    """
    return pwd_context.hash(password)

def verify_token(token: str) -> Optional[str]:
    """
    Verify and decode a JWT token.
    
    Args:
        token (str): JWT token to verify
    
    Returns:
        Optional[str]: Username from token if valid, None if invalid
    
    Note:
        This function uses the application's SECRET_KEY to decode the token
        and returns None if the token is invalid or expired
    """
    try:
        # Attempt to decode the token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        return username
    except JWTError:
        # Return None if token is invalid or expired
        return None