from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine
from app.models import user, carbon  # Import models to create tables
from app.api.v1 import auth, users, carbon as carbon_routes

"""
Main FastAPI Application

This is the entry point for your EcoTrack API.
It configures the FastAPI app, middleware, and routes.
"""

# Create database tables
# This will create all tables defined in your models if they don't exist
user.Base.metadata.create_all(bind=engine)
carbon.Base.metadata.create_all(bind=engine)

# Create FastAPI application instance
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Personal Carbon Footprint Management Platform - Track, analyze, and reduce your environmental impact",
    openapi_url=f"{settings.API_V1_STR}/openapi.json" if settings.DEBUG else None,
    docs_url=f"{settings.API_V1_STR}/docs" if settings.DEBUG else None,
    redoc_url=f"{settings.API_V1_STR}/redoc" if settings.DEBUG else None,
)

# Configure CORS (Cross-Origin Resource Sharing)
# This allows your frontend (React/Next.js) to make requests to your API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",      # Next.js development server
        "http://127.0.0.1:3000",     # Alternative localhost
        "http://localhost:3001",      # Alternative React port
        "https://your-domain.com",    # Your production frontend domain
    ],
    allow_credentials=True,           # Allow cookies and auth headers
    allow_methods=["*"],              # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],              # Allow all headers (Authorization, Content-Type, etc.)
)

# Include API routers with prefixes and tags
# Tags help organize the API documentation
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_STR}/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix=f"{settings.API_V1_STR}/users",
    tags=["User Management"]
)

app.include_router(
    carbon_routes.router,
    prefix=f"{settings.API_V1_STR}/carbon",
    tags=["Carbon Tracking"]
)

# Root endpoint - API health check
@app.get("/")
async def root():
    """
    Root endpoint that provides basic API information.
    
    This is useful for:
    - Verifying the API is running
    - Getting basic API information
    - Health checks from monitoring systems
    """
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "docs_url": f"{settings.API_V1_STR}/docs" if settings.DEBUG else "Documentation disabled in production",
        "status": "healthy"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring and deployment systems.
    
    Returns basic system health information.
    Used by Docker, Kubernetes, load balancers, etc.
    """
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "version": settings.VERSION,
        "timestamp": "2025-01-01T00:00:00Z"  # In production, use actual timestamp
    }

# API info endpoint
@app.get(f"{settings.API_V1_STR}/info")
async def api_info():
    """
    Detailed API information endpoint.
    
    Provides information about available endpoints and features.
    Useful for frontend developers and API consumers.
    """
    return {
        "project_name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "features": {
            "authentication": "JWT token-based authentication",
            "carbon_tracking": "Multi-category carbon footprint tracking",
            "analytics": "Personal carbon insights and recommendations",
            "user_management": "Profile management and settings"
        },
        "endpoints": {
            "auth": f"{settings.API_V1_STR}/auth",
            "users": f"{settings.API_V1_STR}/users", 
            "carbon": f"{settings.API_V1_STR}/carbon"
        },
        "documentation": f"{settings.API_V1_STR}/docs" if settings.DEBUG else "Available in development mode"
    }

# Run the application
if __name__ == "__main__":
    import uvicorn
    
    # Development server configuration
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",           # Listen on all interfaces
        port=8000,                # Default FastAPI port
        reload=settings.DEBUG,    # Auto-reload on code changes in development
        log_level="info" if settings.DEBUG else "warning"
    )