from typing import Dict, Any
from app.models.carbon import ActivityType, TransportMode

"""
Carbon Footprint Calculator

This module contains the core business logic for calculating CO2 emissions.
Emission factors are based on UK government data and international standards.

Key Concepts:
- Emission Factor: Amount of CO2 produced per unit of activity
- Activity Types: Different categories of carbon-producing activities
- Calculation: Activity Amount × Emission Factor = CO2 Emissions
"""

# UK average emission factors (kg CO2 per unit)
# These values come from UK Department for Business, Energy & Industrial Strategy
EMISSION_FACTORS = {
    "transport": {
        # kg CO2 per kilometer
        TransportMode.CAR: 0.171,      # Average petrol car
        TransportMode.BUS: 0.089,      # Public bus per passenger
        TransportMode.TRAIN: 0.041,    # Electric train per passenger
        TransportMode.FLIGHT: 0.255,   # Domestic flight per passenger km
        TransportMode.BIKE: 0.0,       # Zero direct emissions
        TransportMode.WALK: 0.0,       # Zero direct emissions
    },
    "energy": {
        # kg CO2 per kWh (kilowatt-hour)
        "uk_grid": 0.233,      # UK electricity grid average
        "solar": 0.045,        # Solar panel lifecycle emissions
        "wind": 0.011,         # Wind turbine lifecycle emissions
    },
    "food": {
        # kg CO2 per kg of food
        "beef": 27.0,          # High due to methane from cattle
        "lamb": 39.0,          # Highest emissions
        "pork": 12.1,          # Medium emissions
        "chicken": 6.9,        # Lower than red meat
        "fish": 6.1,           # Varies by type and source
        "vegetarian": 2.0,     # Plant-based meals
        "vegan": 1.5,          # Lowest emissions
    }
}

def calculate_carbon_footprint(entry_data: Dict[str, Any]) -> float:
    """
    Main calculation function that routes to specific calculators.
    
    Args:
        entry_data: Dictionary containing activity information
        
    Returns:
        Carbon emissions in kg CO2
        
    This function acts as a dispatcher, calling the appropriate
    calculation method based on the activity type.
    """
    activity_type = entry_data.get("activity_type")
    
    # Route to specific calculation based on activity type
    if activity_type == ActivityType.TRANSPORT:
        return calculate_transport_emissions(entry_data)
    elif activity_type == ActivityType.ENERGY:
        return calculate_energy_emissions(entry_data)
    elif activity_type == ActivityType.FOOD:
        return calculate_food_emissions(entry_data)
    else:
        # Unknown activity type, return 0
        return 0.0

def calculate_transport_emissions(data: Dict[str, Any]) -> float:
    """
    Calculate CO2 emissions for transportation activities.
    
    Formula: Distance (km) × Emission Factor (kg CO2/km) = Total CO2 (kg)
    
    Args:
        data: Must contain 'transport_mode' and 'distance_km'
        
    Returns:
        CO2 emissions in kg
    """
    transport_mode = data.get("transport_mode")
    distance_km = data.get("distance_km", 0)
    
    if transport_mode and distance_km:
        # Get emission factor for this transport mode
        factor = EMISSION_FACTORS["transport"].get(transport_mode, 0)
        return factor * distance_km
    return 0.0

def calculate_energy_emissions(data: Dict[str, Any]) -> float:
    """
    Calculate CO2 emissions for energy consumption.
    
    Formula: Energy Used (kWh) × Emission Factor (kg CO2/kWh) = Total CO2 (kg)
    
    Args:
        data: Must contain 'energy_kwh' and optionally 'energy_source'
        
    Returns:
        CO2 emissions in kg
    """
    energy_kwh = data.get("energy_kwh", 0)
    energy_source = data.get("energy_source", "uk_grid")  # Default to grid electricity
    
    # Get emission factor for energy source
    factor = EMISSION_FACTORS["energy"].get(energy_source, 0.233)  # Default to UK grid
    return factor * energy_kwh

def calculate_food_emissions(data: Dict[str, Any]) -> float:
    """
    Calculate CO2 emissions for food consumption.
    
    Formula: Food Weight (kg) × Emission Factor (kg CO2/kg food) = Total CO2 (kg)
    
    Args:
        data: Must contain 'food_category'
        
    Returns:
        CO2 emissions in kg
        
    Note: We assume an average meal size of 0.5kg.
    In a real app, you might ask users for portion sizes or meal weights.
    """
    food_category = data.get("food_category", "vegetarian")
    
    # Assuming average meal size of 0.5kg
    # This could be made more sophisticated with portion size inputs
    meal_weight = 0.5
    
    # Get emission factor for food category
    factor = EMISSION_FACTORS["food"].get(food_category, 2.0)  # Default to vegetarian
    return factor * meal_weight