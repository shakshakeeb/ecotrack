from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import User as UserSchema, UserUpdate

"""
User Management API Routes

These endpoints handle user profile operations:
- Get current user profile
- Update user profile  
- Get user's carbon tracking statistics
- Manage user account settings
"""

# Create router for user endpoints
router = APIRouter()

@router.get("/me", response_model=UserSchema)
def get_current_user_profile(
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Get the current authenticated user's profile.
    
    This endpoint returns all user information except the password.
    Used for populating user profile pages and navigation bars.
    
    Frontend usage:
    GET /api/v1/users/me
    Authorization: Bearer <jwt_token>
    
    Returns user profile with:
    - Basic info (email, username, full_name)
    - Settings (location, monthly_carbon_target)  
    - Timestamps (created_at, updated_at)
    """
    return current_user

@router.put("/me", response_model=UserSchema)
def update_current_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update the current authenticated user's profile.
    
    This endpoint allows users to modify their profile information.
    Only provided fields will be updated (partial updates supported).
    
    Frontend usage:
    PUT /api/v1/users/me
    Authorization: Bearer <jwt_token>
    {
        "full_name": "Updated Name",
        "location": "New City, Country",
        "monthly_carbon_target": 1.5
    }
    """
    
    # Update only the fields that were provided
    update_data = user_update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    # Save changes to database
    db.commit()
    db.refresh(current_user)
    
    return current_user

@router.get("/me/stats")
def get_user_carbon_stats(
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get carbon footprint statistics for the current user.
    
    This endpoint calculates and returns:
    - Total carbon footprint (all time)
    - Monthly totals and averages
    - Progress towards monthly target
    - Breakdown by activity type
    - Recent trends
    
    Frontend usage:
    GET /api/v1/users/me/stats
    Authorization: Bearer <jwt_token>
    """
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    from app.models.carbon import CarbonEntry, ActivityType
    
    # Get current date for calculations
    now = datetime.now()
    current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # Total carbon footprint (all time)
    total_carbon = db.query(func.sum(CarbonEntry.carbon_amount)).filter(
        CarbonEntry.user_id == current_user.id
    ).scalar() or 0.0
    
    # Current month's carbon footprint
    monthly_carbon = db.query(func.sum(CarbonEntry.carbon_amount)).filter(
        CarbonEntry.user_id == current_user.id,
        CarbonEntry.date_recorded >= current_month_start
    ).scalar() or 0.0
    
    # Daily average for current month
    days_in_month = now.day
    daily_average = monthly_carbon / days_in_month if days_in_month > 0 else 0.0
    
    # Progress towards monthly target
    target_progress = (monthly_carbon / (current_user.monthly_carbon_target * 1000)) * 100 if current_user.monthly_carbon_target > 0 else 0.0
    
    # Breakdown by activity type (current month)
    breakdown_query = db.query(
        CarbonEntry.activity_type,
        func.sum(CarbonEntry.carbon_amount).label('total')
    ).filter(
        CarbonEntry.user_id == current_user.id,
        CarbonEntry.date_recorded >= current_month_start
    ).group_by(CarbonEntry.activity_type).all()
    
    breakdown_by_category = {}
    for activity_type, total in breakdown_query:
        breakdown_by_category[activity_type.value] = round(float(total), 2)
    
    # Recent entries count
    recent_entries = db.query(func.count(CarbonEntry.id)).filter(
        CarbonEntry.user_id == current_user.id,
        CarbonEntry.date_recorded >= now - timedelta(days=7)
    ).scalar() or 0
    
    return {
        "total_kg_co2": round(total_carbon, 2),
        "daily_average": round(daily_average, 2),
        "monthly_total": round(monthly_carbon, 2),
        "target_progress": round(target_progress, 1),
        "breakdown_by_category": breakdown_by_category,
        "monthly_target_kg": current_user.monthly_carbon_target * 1000,  # Convert tonnes to kg
        "recent_entries_count": recent_entries,
        "days_tracked_this_month": days_in_month
    }

@router.delete("/me")
def deactivate_user_account(
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deactivate the current user's account (soft delete).
    
    This endpoint:
    - Sets is_active = False (preserves data for potential recovery)
    - Keeps all carbon tracking data
    - User can no longer log in
    - Account can be reactivated by admin if needed
    
    Frontend usage:
    DELETE /api/v1/users/me
    Authorization: Bearer <jwt_token>
    """
    
    # Soft delete - set account as inactive
    current_user.is_active = False
    db.commit()
    
    return {
        "message": "Account deactivated successfully",
        "detail": "Your account has been deactivated. Contact support to reactivate."
    }

@router.post("/me/reactivate")  
def reactivate_user_account(
    current_user: User = Depends(deps.get_current_user),  # Note: not active user
    db: Session = Depends(get_db)
):
    """
    Reactivate a deactivated user account.
    
    This endpoint allows users to reactivate their own accounts
    if they were previously deactivated.
    
    Frontend usage:
    POST /api/v1/users/me/reactivate
    Authorization: Bearer <jwt_token>
    """
    
    if current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is already active"
        )
    
    # Reactivate the account
    current_user.is_active = True
    db.commit()
    
    return {
        "message": "Account reactivated successfully",
        "detail": "Welcome back! Your account is now active."
    }