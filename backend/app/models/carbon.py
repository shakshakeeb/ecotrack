from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base

"""
Carbon Tracking Models

These models handle carbon footprint tracking for different activity types.
Each CarbonEntry represents a single carbon-producing activity recorded by a user.
EmissionFactor stores the data needed to calculate emissions for different activities.
"""

class ActivityType(enum.Enum):
    """
    Enum for different types of carbon-producing activities.
    
    This ensures data consistency and provides validation at the database level.
    Each activity type may have different calculation methods and required fields.
    """
    TRANSPORT = "transport"  # Cars, buses, flights, etc.
    ENERGY = "energy"        # Electricity, heating, etc.
    FOOD = "food"           # Meals and food consumption
    WASTE = "waste"         # Garbage, recycling impact
    SHOPPING = "shopping"   # Consumer goods purchases

class TransportMode(enum.Enum):
    """
    Enum for different transportation methods.
    
    Each mode has different emission factors (CO2 per km).
    Used specifically for TRANSPORT activity types.
    """
    CAR = "car"
    BUS = "bus" 
    TRAIN = "train"
    FLIGHT = "flight"
    BIKE = "bike"      # Zero direct emissions
    WALK = "walk"      # Zero direct emissions

class CarbonEntry(Base):
    """
    Individual carbon footprint entries recorded by users.
    
    This table stores each carbon-producing activity with:
    - Link to the user who recorded it
    - Activity type and calculated emissions
    - Activity-specific data (distance, energy usage, etc.)
    - Timestamp for tracking trends over time
    """
    __tablename__ = "carbon_entries"
    
    # Primary key and user relationship
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Core carbon tracking fields
    activity_type = Column(Enum(ActivityType), nullable=False)
    description = Column(String)  # Optional user description
    carbon_amount = Column(Float, nullable=False)  # Calculated CO2 in kg
    date_recorded = Column(DateTime(timezone=True), server_default=func.now())
    
    # Transport-specific fields (only used when activity_type = TRANSPORT)
    transport_mode = Column(Enum(TransportMode))
    distance_km = Column(Float)  # Distance traveled
    
    # Energy-specific fields (only used when activity_type = ENERGY)
    energy_kwh = Column(Float)  # Energy consumed in kilowatt-hours
    energy_source = Column(String)  # grid, solar, wind, etc.
    
    # Food-specific fields (only used when activity_type = FOOD)  
    meal_type = Column(String)  # breakfast, lunch, dinner, snack
    food_category = Column(String)  # beef, vegetarian, vegan, etc.
    
    # Relationship back to User
    # This creates a bidirectional relationship with the User model
    owner = relationship("User", back_populates="carbon_entries")

class EmissionFactor(Base):
    """
    Database of emission factors for calculating carbon footprints.
    
    This table stores the CO2 emission rates for different activities.
    For example: "car transport produces 0.171 kg CO2 per km"
    
    This allows us to:
    - Update emission factors without changing code
    - Support different regions (UK vs US factors)
    - Track when factors were last updated
    - Add new activity types easily
    """
    __tablename__ = "emission_factors"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, nullable=False)  # transport, energy, food
    subcategory = Column(String, nullable=False)  # car, electricity, beef
    factor_kg_co2 = Column(Float, nullable=False)  # kg CO2 per unit
    unit = Column(String, nullable=False)  # km, kwh, kg
    region = Column(String, default="UK")  # Geographic region
    source = Column(String)  # Where the data came from
    last_updated = Column(DateTime(timezone=True), server_default=func.now())
    
    # Example entries:
    # category="transport", subcategory="car", factor_kg_co2=0.171, unit="km"
    # category="energy", subcategory="uk_grid", factor_kg_co2=0.233, unit="kwh"  
    # category="food", subcategory="beef", factor_kg_co2=27.0, unit="kg"