from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str
    VERSION: str
    API_V1_STR: str
    
    # Database
    DATABASE_URL: str
    
    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # Keep reasonable defaults
    ALGORITHM: str = "HS256"  # Keep reasonable defaults
    
    # Redis
    # REDIS_URL: str  # Commented for future use
    
    # Environment
    ENVIRONMENT: str
    DEBUG: bool

    class Config:
        env_file = "../.env"

settings = Settings()