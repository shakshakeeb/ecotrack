from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.carbon import CarbonEntry, ActivityType, TransportMode
from app.schemas.carbon import CarbonEntryCreate, CarbonEntry as CarbonEntrySchema
from app.utils.carbon_calculator import calculate_carbon_footprint

"""
Carbon Tracking API Routes

These endpoints handle carbon footprint tracking:
- Record new carbon activities
- Calculate CO2 emissions automatically
- Retrieve user's carbon history
- Filter and search carbon entries
- Get activity-specific insights
"""

# Create router for carbon tracking endpoints
router = APIRouter()

@router.post("/entries", response_model=CarbonEntrySchema, status_code=status.HTTP_201_CREATED)
def create_carbon_entry(
    entry_create: CarbonEntryCreate,
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Record a new carbon footprint activity.
    
    This endpoint:
    1. Receives activity data from frontend form
    2. Calculates CO2 emissions using emission factors
    3. Stores the entry in the database
    4. Returns the created entry with calculated emissions
    
    Frontend usage:
    POST /api/v1/carbon/entries
    Authorization: Bearer <jwt_token>
    {
        "activity_type": "transport",
        "transport_mode": "car", 
        "distance_km": 25.5,
        "description": "Drive to work"
    }
    """
    
    # Convert Pydantic model to dict for calculation
    entry_data = entry_create.dict()
    
    # Calculate carbon footprint using our utility function
    calculated_carbon = calculate_carbon_footprint(entry_data)
    
    if calculated_carbon <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to calculate carbon footprint. Please check your input data."
        )
    
    # Create the carbon entry in database
    db_entry = CarbonEntry(
        user_id=current_user.id,
        activity_type=entry_create.activity_type,
        description=entry_create.description,
        carbon_amount=calculated_carbon,
        
        # Transport fields
        transport_mode=entry_create.transport_mode,
        distance_km=entry_create.distance_km,
        
        # Energy fields  
        energy_kwh=entry_create.energy_kwh,
        energy_source=entry_create.energy_source,
        
        # Food fields
        meal_type=entry_create.meal_type,
        food_category=entry_create.food_category
    )
    
    # Save to database
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    return db_entry

@router.get("/entries", response_model=List[CarbonEntrySchema])
def get_carbon_entries(
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of entries to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of entries to return"),
    activity_type: Optional[ActivityType] = Query(None, description="Filter by activity type"),
    days: Optional[int] = Query(None, ge=1, le=365, description="Number of days to look back")
):
    """
    Get user's carbon footprint entries with optional filtering.
    
    This endpoint supports:
    - Pagination (skip/limit)
    - Activity type filtering (transport, energy, food)
    - Date range filtering (last N days)
    - Ordered by most recent first
    
    Frontend usage:
    GET /api/v1/carbon/entries?limit=50&activity_type=transport&days=30
    Authorization: Bearer <jwt_token>
    """
    
    # Start with base query for current user
    query = db.query(CarbonEntry).filter(CarbonEntry.user_id == current_user.id)
    
    # Apply activity type filter if provided
    if activity_type:
        query = query.filter(CarbonEntry.activity_type == activity_type)
    
    # Apply date range filter if provided
    if days:
        cutoff_date = datetime.now() - timedelta(days=days)
        query = query.filter(CarbonEntry.date_recorded >= cutoff_date)
    
    # Order by most recent first, apply pagination
    entries = query.order_by(CarbonEntry.date_recorded.desc()).offset(skip).limit(limit).all()
    
    return entries

@router.get("/entries/{entry_id}", response_model=CarbonEntrySchema)
def get_carbon_entry(
    entry_id: int,
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific carbon entry by ID.
    
    Users can only access their own entries.
    Used for detailed views or editing forms.
    
    Frontend usage:
    GET /api/v1/carbon/entries/123
    Authorization: Bearer <jwt_token>
    """
    
    entry = db.query(CarbonEntry).filter(
        CarbonEntry.id == entry_id,
        CarbonEntry.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carbon entry not found"
        )
    
    return entry

@router.delete("/entries/{entry_id}")
def delete_carbon_entry(
    entry_id: int,
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a specific carbon entry.
    
    Users can only delete their own entries.
    This is a hard delete - the entry is permanently removed.
    
    Frontend usage:
    DELETE /api/v1/carbon/entries/123
    Authorization: Bearer <jwt_token>
    """
    
    entry = db.query(CarbonEntry).filter(
        CarbonEntry.id == entry_id,
        CarbonEntry.user_id == current_user.id
    ).first()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carbon entry not found"
        )
    
    db.delete(entry)
    db.commit()
    
    return {"message": "Carbon entry deleted successfully"}

@router.get("/insights/transport")
def get_transport_insights(
    current_user: User = Depends(deps.get_current_active_user),
    db: Session = Depends(get_db),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze")
):
    """
    Get insights specific to transport activities.
    
    Returns analysis of:
    - Most used transport modes
    - Total distance traveled
    - Average emissions per km
    - Recommendations for improvement
    
    Frontend usage:
    GET /api/v1/carbon/insights/transport?days=30
    Authorization: Bearer <jwt_token>
    """
    from sqlalchemy import func
    
    # Date range for analysis
    cutoff_date = datetime.now() - timedelta(days=days)
    
    # Transport mode breakdown
    transport_breakdown = db.query(
        CarbonEntry.transport_mode,
        func.sum(CarbonEntry.carbon_amount).label('total_emissions'),
        func.sum(CarbonEntry.distance_km).label('total_distance'),
        func.count(CarbonEntry.id).label('trip_count')
    ).filter(
        CarbonEntry.user_id == current_user.id,
        CarbonEntry.activity_type == ActivityType.TRANSPORT,
        CarbonEntry.date_recorded >= cutoff_date,
        CarbonEntry.transport_mode.isnot(None)
    ).group_by(CarbonEntry.transport_mode).all()
    
    insights = []
    total_transport_emissions = 0
    total_distance = 0
    
    for mode, emissions, distance, trips in transport_breakdown:
        if mode and emissions and distance:
            total_transport_emissions += float(emissions)
            total_distance += float(distance)
            
            insights.append({
                "transport_mode": mode.value,
                "total_emissions_kg": round(float(emissions), 2),
                "total_distance_km": round(float(distance), 2),
                "trip_count": trips,
                "avg_emissions_per_km": round(float(emissions) / float(distance), 3),
                "avg_distance_per_trip": round(float(distance) / trips, 2)
            })
    
    # Sort by emissions (highest first)
    insights.sort(key=lambda x: x['total_emissions_kg'], reverse=True)
    
    return {
        "period_days": days,
        "total_transport_emissions_kg": round(total_transport_emissions, 2),
        "total_distance_km": round(total_distance, 2),
        "transport_breakdown": insights,
        "recommendations": generate_transport_recommendations(insights)
    }

def generate_transport_recommendations(insights: list) -> list:
    """
    Generate personalized recommendations based on transport data.
    
    This function analyzes transport patterns and suggests improvements.
    """
    recommendations = []
    
    if not insights:
        return ["Start tracking your transport activities to get personalized recommendations!"]
    
    # Find highest emission transport mode
    highest_emission_mode = insights[0] if insights else None
    
    if highest_emission_mode:
        mode = highest_emission_mode['transport_mode']
        emissions = highest_emission_mode['total_emissions_kg']
        
        if mode == 'car' and emissions > 50:
            recommendations.append(
                f"Consider using public transport or cycling for some of your {highest_emission_mode['trip_count']} car trips. "
                f"This could reduce your transport emissions by up to 60%."
            )
        elif mode == 'flight' and emissions > 100:
            recommendations.append(
                "Flying has the highest carbon impact per km. Consider video calls for business meetings "
                "or trains for shorter domestic trips."
            )
        
        # Check for positive patterns
        bike_data = next((x for x in insights if x['transport_mode'] == 'bike'), None)
        walk_data = next((x for x in insights if x['transport_mode'] == 'walk'), None)
        
        if bike_data or walk_data:
            recommendations.append(
                "Great job using low-carbon transport options! Keep up the cycling and walking."
            )
    
    if len(recommendations) == 0:
        recommendations.append("Your transport emissions look good! Keep making conscious travel choices.")
    
    return recommendations

@router.get("/calculate")
def calculate_emissions_preview(
    activity_type: ActivityType,
    transport_mode: Optional[TransportMode] = None,
    distance_km: Optional[float] = None,
    energy_kwh: Optional[float] = None,
    energy_source: Optional[str] = None,
    food_category: Optional[str] = None
):
    """
    Calculate CO2 emissions without saving to database.
    
    This endpoint allows frontend to show real-time calculations
    as users fill out forms, providing immediate feedback.
    
    Frontend usage:
    GET /api/v1/carbon/calculate?activity_type=transport&transport_mode=car&distance_km=25
    
    Returns calculated emissions for preview purposes.
    """
    
    # Build data dictionary from query parameters
    calculation_data = {
        "activity_type": activity_type,
        "transport_mode": transport_mode,
        "distance_km": distance_km,
        "energy_kwh": energy_kwh,
        "energy_source": energy_source,
        "food_category": food_category
    }
    
    # Calculate emissions
    calculated_emissions = calculate_carbon_footprint(calculation_data)
    
    return {
        "activity_type": activity_type.value,
        "calculated_emissions_kg": round(calculated_emissions, 3),
        "calculation_inputs": {k: v for k, v in calculation_data.items() if v is not None}
    }