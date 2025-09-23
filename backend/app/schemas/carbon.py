from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.carbon import ActivityType, TransportMode

class CarbonEntryBase(BaseModel):
    activity_type: ActivityType
    description: Optional[str] = None
    transport_mode: Optional[TransportMode] = None
    distance_km: Optional[float] = None
    energy_kwh: Optional[float] = None
    energy_source: Optional[str] = None
    meal_type: Optional[str] = None
    food_category: Optional[str] = None

class CarbonEntryCreate(CarbonEntryBase):
    pass

class CarbonEntry(CarbonEntryBase):
    id: int
    user_id: int
    carbon_amount: float
    date_recorded: datetime
    
    class Config:
        from_attributes = True

class CarbonSummary(BaseModel):
    total_kg_co2: float
    daily_average: float
    monthly_total: float
    target_progress: float  # percentage
    breakdown_by_category: dict